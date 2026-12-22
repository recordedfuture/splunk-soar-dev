# Integration tests

## 1. Start a Splunk SOAR instance

Start splunk-soar in smeden:

```bash
@smeden create_int splunk_soar dev current 72
```

NOTE: **The start of the instance takes around 30min.**

Login
username: soar_local_admin
password: (check keeper at Admin login for splunk soar)

## 2. Install the app

Build the package with `inv package` and install it (see [Install the app on host](../readme.md#install-the-app-on-host)).
You do not need to configure an asset. The tests create their own assets.

## 3. Get a token for the automation user

Go to `Administration > User Management > Users` and open the `automation` user (or add a user of type automation). Copy its token.

The user needs the role `Administrator`. The tests create assets and read apps, and the `Automation` role alone gets HTTP 403 for these calls.

## 4. Install the dependencies

`pi-testing-framework` is an internal package. Install it from Artifactory (VPN required):

```shell
pip install -r requirements.txt
pip install -r integration_tests/requirements.txt --index-url https://repo.recfut.com/artifactory/api/pypi/python/simple
```

## 5. Set the environment variables

You can copy `.env.example` from the repo root to your own env file and source it.

| Variable | Required | Description |
| --- | --- | --- |
| `PHOST` | yes | Host name of the SOAR instance, for example `in-1137a.recfut.net` |
| `PTOK` | yes | Token of the automation user (`ph-auth-token`) |
| `RF_TOKEN` | yes | Recorded Future API token. The tests put it in the assets that they create |
| `SOAR_VERIFY_SSL` | no | Set to `1` to verify the TLS certificate. Off by default for the self-signed certificate of test instances |
| `TEST_ENV` | no | Environment of the `pi-testing-framework` IOC samples (`set_ioc_data` of `BaseTest`). Default `prod`. Use `prod` or `bfi_qa`, because the assets use the production gateway |

```bash
export PHOST="in-1137a.recfut.net"
export PTOK=<token>
export RF_TOKEN=<token>
```

## 6. Run the tests

Run the commands from the repo root:

```shell
# All integration tests
python -m unittest discover -s integration_tests -t .

# One file, one class or one test
python -m unittest integration_tests.test_ip
python -m unittest integration_tests.test_ip.IpTest
python -m unittest integration_tests.test_ip.IpTest.test_ip_reputation

# All integration tests with JUnit XML reports (one file for each test class) in test-reports/
python -m xmlrunner discover -s integration_tests -t . -o test-reports
```

A full run takes about 12 minutes (74 tests).

## What the tests change

On the SOAR instance:

- Each test run creates one asset `QA asset <random>` that all tests share. SOAR shows the name in lowercase. The tests for a wrong token and for on poll create more assets. The tests do not delete assets.
- Each test run creates one container (event) `QA Event: <run id>` with the tag `qa-it`. All tests of the run use this container for their actions. The container has one artifact for each test entity in `TEST_ARTIFACTS` of `integration_tests/constants.py`. The artifacts do not start playbooks (`run_automation` is off). The on poll test ingests one malicious sites playbook alert into its own container. The tests do not delete containers.

## Rules for the integration tests

- Each action in `splunk-soar/recordedfuture.json` must have at least one test.
- Put the tests of one functionality in one file, for example `test_links.py` or `test_detection_rules.py`.
- Use the helpers in `integration_tests/utils.py` and the base class `SoarIntBaseTest` in `integration_tests/integration_base_test.py`. Put shared test data in `integration_tests/constants.py`.
- Run each action with `self.run_action`. Always pass `is_successful=True` or `is_successful=False`. The method verifies the action status and returns the action result.
- Take the IOCs (IP address, domain, hash, URL, vulnerability) from the `pi-testing-framework` samples (`IOC_SAMPLES` in `integration_tests/constants.py`). Do not use other public values.
- The tests run actions as a user does in the UI. If a parameter value is an artifact value of the test container, the action runs on that artifact (`context.artifact_id`). Other values, for example random or unknown values, run without an artifact, as values that a user types in.
- A test for a known app defect keeps the correct expected result and has the decorator `@unittest.expectedFailure`. Its docstring starts with `Known defect:`. The next docstring line links the Jira ticket: `For https://recordedfuture.atlassian.net/browse/<ticket key>`. When the app is fixed, unittest reports an unexpected success and the run fails. Then remove the decorator.
- `@unittest.expectedFailure` also hides errors (for example a network error).
- `test_data_paths.py` checks that the data paths declared in `recordedfuture.json` match the real action results. It checks the summary keys and the first key after `action_result.data.*` (for example `entity` in `action_result.data.*.entity.name`). It does not check deeper keys. Actions that do not match today are in `KNOWN_MISMATCH_ACTIONS`. When you fix an action, move it out of that list.
