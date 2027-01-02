from .utils import SetupError, run


def get_config(key: str) -> str | None:
    cmd = "git", "config", "--global", "--get", key

    try:
        return run(cmd, output=True)
    except SetupError:
        return None
