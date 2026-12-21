import os

# pi-testing-framework reads TEST_ENV on import. The assets use the production gateway, so the IOC samples must be the ones of prod
os.environ.setdefault("TEST_ENV", "prod")
