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

- **Integration tests** in `integration_tests/`. They run with `unittest` against a live Splunk SOAR instance with the app installed. They send all REST calls through `do_request` of `pi-testing-framework`. See [integration_tests/readme.md](integration_tests/readme.md) for the setup, the run commands and the rules.

### Install the app on host

Apps > Install App. Then drop the app from the generated from the command `inv package`.
You need to set the "Asset name" and the Recorded Future API token.

### Testing the installed app manually
