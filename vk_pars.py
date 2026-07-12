"""Generate student/teacher fixtures from VK user search."""

from __future__ import annotations

import collections
import collections.abc
import os
import random

# vk==2.0.2 imports collections.Iterable, removed in Python 3.10+.
if not hasattr(collections, "Iterable"):
    collections.Iterable = collections.abc.Iterable

import vk


class Mixim:
    """Helpers that randomize department, degree, paths and book numbers."""

    kafedra = (
        "радиофизика",
        "радиофизика",
        "наноэлектроника",
        "програмирования",
        "технофизика",
    )
    degree = ("кандидат наук", "доктор наук")

    endName = """Данилевна
Антониновна
Тимофеевна
Кириллович
Мечиславович
Елизарович
Мечиславович
Юлиевна
Прокофиевич
Андрияновна
Алексеевич
Михеевна
Станиславовна
Анатолиевна
Афанасиевна
Глебович
Самсонович
Леонтиевич
Игоревич
Эрнстович"""
    rPath = ("Test", "dock")

    def _getKafedra(self):
        return random.choice(self.kafedra)

    def _getEndname(self):
        return random.choice(self.endName.replace("\t", "").split("\n"))

    def _getDeegree(self):
        return random.choice(self.degree)

    def _getBookCheck(self):
        number = random.randint(10000000, 99999999)
        suffix = random.choice(("ДФ", "ФС", "БС"))
        return f"{number}-{suffix}"

    def _getFNAME(self):
        return f"{random.randint(100, 100000)}.pdf"

    def _getFPasth(self, name):
        folder_id = random.randint(100, 100000)
        folder = random.choice(self.rPath)
        return f"/{folder_id}/{folder}/{name}.pdf"

    def _getFullPath(self):
        gen = self._getFNAME()
        folder_id = random.randint(100, 100000)
        folder = random.choice(self.rPath)
        return (f"/{folder_id}/{folder}/{gen}", gen)

    def _getCom(self):
        return random.randint(0, 2000)


class genTable(Mixim):
    """Fetch first/last names via VK search and build table rows."""

    vk_autch = {
        "myLogin": "*",
        "myPassword": "****",
        "myApp_id": "**",
        "v": "5.103",
    }
    vk_api = None

    def __init__(self, dicts="фапрсдл"):
        self.vk_start()
        self.dicts = dicts  # search query characters / tokens for users.search(q=...)

    def _vk_auth_config(self):
        return {
            "myLogin": os.getenv("VK_LOGIN", self.vk_autch["myLogin"]),
            "myPassword": os.getenv("VK_PASSWORD", self.vk_autch["myPassword"]),
            "myApp_id": os.getenv("VK_APP_ID", self.vk_autch["myApp_id"]),
            "v": os.getenv("VK_API_VERSION", self.vk_autch["v"]),
        }

    def createStudent(self):
        for first_name, second_name in self.__gen():
            yield (
                self._getBookCheck(),
                first_name,
                second_name,
                self._getEndname(),
                self._getKafedra(),
            )

    def createTeachers(self, coint):
        for first_name, second_name in self.__gen(coint):
            yield (
                first_name,
                second_name,
                self._getEndname(),
                self._getKafedra(),
                self._getDeegree(),
            )

    def vk_start(self):
        vk_auth = self._vk_auth_config()
        session = vk.AuthSession(
            app_id=vk_auth["myApp_id"],
            user_login=vk_auth["myLogin"],
            user_password=vk_auth["myPassword"],
        )
        self.vk_api = vk.API(session, v=vk_auth["v"], lang="ru")
        return 0

    def __gen(self, myCount=400):
        del myCount  # kept for API compatibility with callers
        gen_list = []
        for query in self.dicts:
            items = self.vk_api.users.search(q=query, sort="1", count=str(400))["items"]
            gen_list += [
                (person["first_name"], person["last_name"])
                for person in items
                if len(person["last_name"]) > 5 and len(person["first_name"]) > 2
            ]
        return gen_list
