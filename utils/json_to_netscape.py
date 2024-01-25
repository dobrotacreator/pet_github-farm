import json


class JsonToNetscapeConverter:

    def __init__(self, json_file_path: str, result_file_path: str):
        self.__json_file_path = json_file_path
        self.__result_file_path = result_file_path

    def convert(self) -> None:
        with open(self.__json_file_path, 'r') as json_file:
            cookies = json.loads(json_file.read())
            with open(self.__result_file_path, 'w') as res_file:
                formatted_cookies = ["# Netscape HTTP Cookie File", ]
                for cookie in cookies:
                    domain = cookie["domain"]
                    flag = "FALSE"
                    if domain[0] == ".":
                        flag = "TRUE"
                    path = cookie["path"]
                    secure = "TRUE" if cookie["secure"] else "FALSE"
                    expiration = str(cookie.get("expiry", 0))
                    name = cookie["name"]
                    value = cookie["value"]
                    formatted_cookies.append("\t".join([domain, flag, path, secure, expiration, name, value]))
                res_file.write("\n".join(formatted_cookies))
