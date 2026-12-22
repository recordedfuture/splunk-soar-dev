import inspect
import json
from functools import lru_cache
from time import sleep
from time import time
from typing import NamedTuple

from recordedfuture.integrations.pi_testing_framework.exceptions import TestException
from recordedfuture.integrations.pi_testing_framework.utils.helpers import do_request
from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string
from recordedfuture.integrations.pi_testing_framework.utils.loggers.logger import logger

from integration_tests.constants import ACTION_POLL_INTERVAL_SECONDS
from integration_tests.constants import ACTION_RUN_ACTIVE_STATUSES
from integration_tests.constants import ACTION_TIMEOUT_SECONDS
from integration_tests.constants import ASSET_NAME_PREFIX
from integration_tests.constants import BASEURL
from integration_tests.constants import CONTAINER_DESCRIPTION
from integration_tests.constants import CONTAINER_NAME_PREFIX
from integration_tests.constants import CONTAINER_TAG
from integration_tests.constants import MANIFEST_PATH
from integration_tests.constants import PTOK
from integration_tests.constants import RF_BASE_URL
from integration_tests.constants import RF_TOKEN
from integration_tests.constants import SOAR_REQUEST_TIMEOUT_SECONDS
from integration_tests.constants import TEST_ARTIFACTS
from integration_tests.constants import VERIFY_SSL


class Asset(NamedTuple):
    id: int
    app_id: int
    name: str


class Container(NamedTuple):
    id: int
    artifact_ids: dict


class ActionResult(NamedTuple):
    status: str
    message: str
    summary: dict
    data: list
    parameter: dict


def do_soar_request(path, method="GET", payload=None, params=None, expected_status=200):
    """
    Send a request to the Splunk SOAR REST API
    """
    headers = {
        "ph-auth-token": PTOK,
        "Content-Type": "application/json"
    }
    return do_request(
        path=f"{BASEURL}{path}",
        method=method,
        headers=headers,
        json=payload,
        params=params,
        expected_status=expected_status,
        verify=VERIFY_SSL,
        timeout=SOAR_REQUEST_TIMEOUT_SECONDS,
    )


@lru_cache(maxsize=1)
def get_manifest() -> dict:
    """
    Read the app manifest
    """
    with MANIFEST_PATH.open(encoding="utf-8") as manifest_file:
        return json.load(manifest_file)


def get_manifest_action(name) -> dict:
    """
    Get an action of the app manifest by its name
    """
    action = next((action for action in get_manifest().get("actions", []) if action.get("action") == name), None)
    if not action:
        raise TestException(f'Action "{name}" not found in {MANIFEST_PATH}')
    return action


def create_asset(api_token=RF_TOKEN, configuration=None) -> Asset:
    """
    Create a Recorded Future asset with a random name
    """
    manifest = get_manifest()
    name = f"{ASSET_NAME_PREFIX} {generate_random_string()}"
    payload = {
        "name": name,
        "product_vendor": manifest.get("product_vendor"),
        "product_name": manifest.get("product_name"),
        "configuration": {
            "recordedfuture_base_url": RF_BASE_URL,
            "recordedfuture_api_token": api_token,
            "recordedfuture_verify_ssl": True,
            **(configuration or {}),
        },
    }
    resp = do_soar_request(path="/asset", method="POST", payload=payload)
    asset_id = resp.get("id")
    if not asset_id:
        raise TestException(f'No asset id in the response to create asset "{name}": {resp}')
    app_id = do_soar_request(path=f"/asset/{asset_id}").get("app")
    if not app_id:
        raise TestException(f'No app id in the record of asset "{name}" ({asset_id})')
    logger.debug(f'*** Created asset "{name}" with id {asset_id} for app {app_id}')
    return Asset(id=asset_id, app_id=app_id, name=name)


@lru_cache(maxsize=1)
def get_run_id() -> str:
    """
    Get the random id of the test run
    """
    return generate_random_string(number_of_symbols=4)


@lru_cache(maxsize=1)
def get_shared_asset() -> Asset:
    """
    Create the Recorded Future asset that the test run shares
    """
    return create_asset()


@lru_cache(maxsize=1)
def get_shared_container() -> Container:
    """
    Create the container with the test artifacts that the test run shares
    """
    return create_container(name=f"{CONTAINER_NAME_PREFIX} {get_run_id()}", artifacts=TEST_ARTIFACTS)


def create_container(name, artifacts=None) -> Container:
    """
    Create a container with artifacts and return its id and the artifact id of each artifact value
    """
    artifacts = artifacts or []
    payload = {
        "name": name,
        "label": "events",
        "description": CONTAINER_DESCRIPTION,
        "tags": [CONTAINER_TAG],
        "artifacts": [
            {
                "name": artifact.get("name"),
                "label": "event",
                # Do not start the active playbooks of the instance
                "run_automation": False,
                "cef": {artifact.get("cef_field"): artifact.get("value")},
                "cef_types": {artifact.get("cef_field"): artifact.get("cef_types")},
            }
            for artifact in artifacts
        ],
    }
    resp = do_soar_request(path="/container", method="POST", payload=payload)
    container_id = resp.get("id")
    if not container_id:
        raise TestException(f'No container id in the response to create container "{name}": {resp}')
    artifact_results = resp.get("artifacts", [])
    if len(artifact_results) != len(artifacts) or not all(result.get("success") for result in artifact_results):
        raise TestException(f'Not all artifacts were created in container "{name}": {resp}')
    artifact_ids = {}
    for artifact, result in zip(artifacts, artifact_results, strict=True):
        if not result.get("id"):
            raise TestException(f'No id for artifact "{artifact.get("name")}" in container "{name}": {result}')
        artifact_ids[artifact.get("value")] = result.get("id")
    return Container(id=container_id, artifact_ids=artifact_ids)


def get_asset_container_count(asset_id) -> int:
    """
    Count the containers that an asset ingested
    """
    resp = do_soar_request(path="/container", params={"_filter_asset": asset_id, "page_size": 1})
    count = resp.get("count")
    if not isinstance(count, int) or count < 0:
        raise TestException(f"No valid container count for asset {asset_id}: {resp}")
    return count


def get_asset_containers(asset_id) -> list:
    """
    Get the containers that an asset ingested
    """
    return do_soar_request(path="/container", params={"_filter_asset": asset_id, "page_size": 0}).get("data", [])


def get_container_attachments(container_id) -> list:
    """
    Get the vault attachments of a container
    """
    return do_soar_request(path=f"/container/{container_id}/attachments", params={"page_size": 0}).get("data", [])


def get_vault_document(vault_document_id) -> dict:
    """
    Get a vault document
    """
    return do_soar_request(path=f"/vault_document/{vault_document_id}")


def wait_for_result(
        func,
        fargs=(),
        fkwargs=None,
        name=None,
        poll_interval=0.5,
        expected_result=True,
        bypass_exceptions=(AttributeError,),
        timeout=30,
):
    """
    Call func until bool(result) is expected_result or the timeout ends, and return the last result
    """
    if name is None:
        name = func.__name__
    if not fkwargs:
        fkwargs = {}
    sleeping_time = 0
    if not isinstance(expected_result, bool):
        raise TestException(f"Expected result should be of boolean type, instead it is {expected_result}")
    result = None
    waiting_time = time()
    period = poll_interval / 2
    time_to_stop = time() + (timeout if timeout > period else period)
    try:
        caller_name = inspect.stack()[1].function
    except RuntimeError:
        caller_name = inspect.stack()[1].function
    while waiting_time < time_to_stop:
        try:
            result = func(*fargs, **fkwargs)
            if bool(result) is expected_result:
                logger.debug(f'[{caller_name}] Condition "{name}" succeed with result "{bool(result)}" in {sleeping_time} sec')
                return result

        except bypass_exceptions as err:
            logger.debug(f'[{caller_name}] Overriding bypassed "{err.__class__.__name__}" exception in WAIT')
        logger.debug(
            f'Waiting {sleeping_time} sec for condition "{name}" to result "{expected_result}",'
            f' current is "{bool(result) is expected_result}"'
        )

        sleeping_time += poll_interval
        waiting_time += poll_interval
        sleep(poll_interval)

    logger.debug(f'[{caller_name}] Failed waiting for condition "{name}" to result "{expected_result}" in {sleeping_time} sec')
    return result


def wait_for_action_run(action_run_id, raise_exception=True, timeout=ACTION_TIMEOUT_SECONDS) -> None:
    """
    Wait until an action run ends
    """

    action_run = wait_for_result(
        lambda: do_soar_request(path=f"/action_run/{action_run_id}").get("status") not in ACTION_RUN_ACTIVE_STATUSES,
        name=f"*** Waiting for action run #'{action_run_id}' to end",
        poll_interval=ACTION_POLL_INTERVAL_SECONDS,
        timeout=timeout,
    )
    if not action_run and raise_exception:
        raise TestException(f"Action run \"{action_run_id}\" did not end in \"{timeout}\" seconds")


def run_action(action, parameters, container_id, asset, timeout=ACTION_TIMEOUT_SECONDS) -> list:
    """
    Run an app action on a container and return its action results
    """
    payload = {
        "action": action,
        "container_id": container_id,
        "name": f"QA action {action}",
        "targets": [{"app_id": asset.app_id, "assets": [asset.id], "parameters": parameters}],
    }
    resp = do_soar_request(path="/action_run", method="POST", payload=payload)
    action_run_id = resp.get("action_run_id")
    if not action_run_id:
        raise TestException(f'No action run id in the response to run "{action}": {resp}')
    wait_for_action_run(action_run_id=action_run_id, timeout=timeout)
    logger.debug(f'*** Action run #"{action_run_id}" "{action}" ended')

    results = []
    for app_run in do_soar_request(path=f"/action_run/{action_run_id}/app_runs").get("data", []):
        for item in do_soar_request(path=f"/app_run/{app_run.get('id')}/action_result").get("data", []):
            results.append(
                ActionResult(
                    status=item.get("status"),
                    message=item.get("message") or "",
                    summary=item.get("summary") or {},
                    data=item.get("data") or [],
                    parameter=item.get("parameter") or {},
                )
            )
    return results
