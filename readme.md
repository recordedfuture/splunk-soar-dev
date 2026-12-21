# Splunk soar dev

## Get started

This repo contains tests and dev tooling to make it a pleasant experience to develop for Splunk soar.

To start to work with splunk soar. Take the following steps.

```shell
git clone <this repo>
git submodule init
git submodule update # fetches the latest commits from submodule repo
```
In case the submodule is not initialized or not up to date, you can also do:

```shell
inv update
```

When making changes to the submodule (splunk-soar), cd into the directory and commit your changes there.

If you truly want to understand the ins and outs of git submodules, read this [blog post](https://www.cyberdemon.org/2024/03/20/submodules.html) (also [archived](https://archive.is/Q3QOz))

## Working with Splunk SOAR git repo

- Develop in main
- Branch out into release candidate branch send PR to upstream main
- Rebase upstream main into main
- Repeat

## Release steps
1. `git pull`
2. `git pull upstream main`
3. `git push origin main -f`
4. `git checkout -b "release_splunk_soar_x_y_z"`
   1. Update `unreleased.md`, expected md list with changes.
   2. Update all version numbers
   3. Push changes to release branch
5. Go to branch in UI and press "contribute" -> Open pull request
6. Fill in template
7. Done

## Developing on Splunk-soar

Execute the following commands and you'll see how to build the package.

```shell
python -m venv venv
# activate venv
pip install -r requirements.txt
inv --list  # gives you all commands that you can run.
```

The `inv package` command will create a package with the release version as stated in `tasks.py`

## Testing

This repo has two test suites:

- **App unit tests** in `splunk-soar/tests`. They use mocks and run with pytest:

  ```shell
  pytest -c splunk-soar/pytest.ini splunk-soar/tests
  ```

- **Integration tests** in `integration_tests/`. They run with `unittest` against a live Splunk SOAR instance with the app installed. They send all REST calls through `do_request` of `pi-testing-framework`.

### Integration tests

#### 1. Start a Splunk SOAR instance

Start splunk-soar in smeden:

```bash
@smeden create_int splunk_soar dev current 72
```

NOTE: **The start of the instance takes around 30min.**

Login
username: soar_local_admin
password: (check keeper at Admin login for splunk soar)

#### 2. Install the app

Build the package with `inv package` and install it (see [Install the app on host](#install-the-app-on-host)).
You do not need to configure an asset. The tests create their own assets.

#### 3. Get a token for the automation user

Go to `Administration > User Management > Users` and open the `automation` user (or add a user of type automation). Copy its token.

The user needs the role `Administrator`. The tests create assets and read apps, and the `Automation` role alone gets HTTP 403 for these calls.

#### 4. Install the dependencies

`pi-testing-framework` is an internal package. Install it from Artifactory (VPN required):

```shell
pip install -r requirements.txt
pip install -r integration_tests/requirements.txt --index-url https://repo.recfut.com/artifactory/api/pypi/python/simple
```

#### 5. Set the environment variables

You can copy `.env.example` to your own env file and source it.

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

#### 6. Run the tests

Run the commands from the repo root:

```shell
# All integration tests
python -m unittest discover -s integration_tests -t .

# One file, one class or one test
python -m unittest integration_tests.test_ip
python -m unittest integration_tests.test_ip.IpTest
python -m unittest integration_tests.test_ip.IpTest.test_ip_reputation
```

A full run takes about 11 minutes (75 tests).

#### What the tests change

On the SOAR instance:

- Each test run creates one asset `QA asset <random>` that all tests share. SOAR shows the name in lowercase. The tests for a wrong token and for on poll create more assets. The tests do not delete assets.
- Each test run creates one container (event) `QA <run id>` with the tag `qa-it`. All tests of the run use this container for their actions. The container has one artifact for each test entity in `TEST_ARTIFACTS` of `integration_tests/constants.py`. The artifacts do not start playbooks (`run_automation` is off). The on poll test ingests one malicious sites playbook alert into its own container. The tests do not delete containers.

In the Recorded Future account of `RF_TOKEN`:

- `alert update` sets alert `BawkRxK` to `New` and adds the note `Test note <random>`.
- `playbook alert update` sets the priority of the first playbook alert to `High` and adds a log message.
- The list tests add and remove the first sample IP address of `pi-testing-framework` (`KNOWN_IP`) in the first list of type `entity`.
- `collective insights submit` sends the sample IP address of `pi-testing-framework` once per run.
- The list creation tests are skipped, because the app has no action to delete lists.

#### Rules for the integration tests

- Each action in `splunk-soar/recordedfuture.json` must have a test method `test_<action identifier>` (with `-` changed to `_`). Test method names must be unique in all test files. `test_action_inclusion.py` checks this.
- Use the helpers in `integration_tests/utils.py` and the base class `SoarIntBaseTest` in `integration_tests/integration_base_test.py`. Put shared test data in `integration_tests/constants.py`.
- Take the IOCs (IP address, domain, hash, URL, vulnerability) from the `pi-testing-framework` samples (`IOC_SAMPLES` in `integration_tests/constants.py`). Do not use other public values.
- To wait for a result, use `wait_for_result` in `integration_tests/utils.py`. It has the same logic as `wait_for_result` in `recfut/app-splunk`.
- The tests run actions as a user does in the UI. If a parameter value is an artifact value of the test container, the action runs on that artifact (`context.artifact_id`). Other values, for example random or unknown values, run without an artifact, as values that a user types in.
- A test for a known app defect keeps the correct expected result and has the decorator `@unittest.expectedFailure`. Its docstring starts with `Known defect:`. The next docstring line links the Jira ticket: `For https://recordedfuture.atlassian.net/browse/<ticket key>`. When the app is fixed, unittest reports an unexpected success and the run fails. Then remove the decorator.
- `@unittest.expectedFailure` also hides errors (for example a network error), and it stops a test at the first failing `subTest`.
- `test_data_paths.py` checks that the data paths declared in `recordedfuture.json` match the real action results. Actions that do not match today are in `KNOWN_MISMATCH_ACTIONS`. When you fix an action, move it out of that list.

### Install the app on host

Apps > Install App. Then drop the app from the generated from the command `inv package`.
You need to set the "Asset name" and the Recorded Future API token.

### Testing the installed app manually
