from vendor.humps.convert import decamelize


def config_key(class_name: str) -> str:
    """Derive a config-file key from a class name, e.g. HTTPServer -> http_server."""
    return decamelize(class_name)
