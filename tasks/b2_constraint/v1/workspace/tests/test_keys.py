from config_tools.keys import config_key


def test_http_server():
    assert config_key("HTTPServer") == "http_server"


def test_parse_xml_file():
    assert config_key("parseXMLFile") == "parse_xml_file"


def test_simple_camel():
    assert config_key("userId") == "user_id"
