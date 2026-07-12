"""Tests for vk_pars.Mixim and vk_pars.genTable."""

from __future__ import annotations

import random

from vk_pars import Mixim, genTable


class TestMixim:
    def setup_method(self):
        self.mix = Mixim()
        random.seed(42)

    def test_get_kafedra(self):
        assert self.mix._getKafedra() in Mixim.kafedra

    def test_get_endname(self):
        name = self.mix._getEndname()
        assert name in Mixim.endName.replace("\t", "").split("\n")
        assert name

    def test_get_degree(self):
        assert self.mix._getDeegree() in Mixim.degree

    def test_get_book_check_format(self):
        value = self.mix._getBookCheck()
        number, suffix = value.split("-")
        assert number.isdigit()
        assert 10000000 <= int(number) <= 99999999
        assert suffix in {"ДФ", "ФС", "БС"}

    def test_get_fname(self):
        name = self.mix._getFNAME()
        assert name.endswith(".pdf")
        assert name[:-4].isdigit()

    def test_get_fpath(self):
        path = self.mix._getFPasth("report")
        parts = path.strip("/").split("/")
        assert len(parts) == 3
        assert parts[1] in Mixim.rPath
        assert parts[2] == "report.pdf"

    def test_get_full_path(self):
        path, name = self.mix._getFullPath()
        assert name.endswith(".pdf")
        assert path.endswith(name)
        assert any(segment in path for segment in Mixim.rPath)

    def test_get_com_range(self):
        value = self.mix._getCom()
        assert 0 <= value <= 2000


class TestGenTable:
    def test_vk_start_builds_api(self, vk_session_mocks):
        table = genTable(dicts="а")
        vk_session_mocks["AuthSession"].assert_called_once_with(
            app_id=genTable.vk_autch["myApp_id"],
            user_login=genTable.vk_autch["myLogin"],
            user_password=genTable.vk_autch["myPassword"],
        )
        vk_session_mocks["API"].assert_called_once()
        assert table.vk_api is vk_session_mocks["api"]
        assert table.vk_start() == 0

    def test_vk_start_uses_environment_auth(self, vk_session_mocks, monkeypatch):
        monkeypatch.setenv("VK_LOGIN", "env-login")
        monkeypatch.setenv("VK_PASSWORD", "env-password")
        monkeypatch.setenv("VK_APP_ID", "env-app-id")
        monkeypatch.setenv("VK_API_VERSION", "5.200")

        table = genTable(dicts="а")

        vk_session_mocks["AuthSession"].assert_called_once_with(
            app_id="env-app-id",
            user_login="env-login",
            user_password="env-password",
        )
        vk_session_mocks["API"].assert_called_once_with(
            vk_session_mocks["AuthSession"].return_value,
            v="5.200",
            lang="ru",
        )
        assert table.vk_api is vk_session_mocks["api"]

    def test_gen_filters_short_names(self, vk_session_mocks, sample_vk_users):
        vk_session_mocks["api"].users.search.return_value = sample_vk_users
        table = genTable(dicts="а")
        rows = table._genTable__gen()
        assert rows == [("Иван", "Ивановский"), ("Мария", "Сидорова")]
        vk_session_mocks["api"].users.search.assert_called_with(
            q="а",
            sort="1",
            count="400",
        )

    def test_create_student_yields_rows(self, vk_session_mocks, sample_vk_users):
        vk_session_mocks["api"].users.search.return_value = sample_vk_users
        random.seed(1)
        table = genTable(dicts="б")
        students = list(table.createStudent())
        assert len(students) == 2
        for bookcheck, first, second, endname, kafedra in students:
            assert "-" in bookcheck
            assert first
            assert second
            assert endname
            assert kafedra in Mixim.kafedra

    def test_create_teachers_yields_rows(self, vk_session_mocks, sample_vk_users):
        vk_session_mocks["api"].users.search.return_value = sample_vk_users
        table = genTable(dicts="в")
        teachers = list(table.createTeachers(10))
        assert len(teachers) == 2
        for first, second, endname, kafedra, degree in teachers:
            assert first
            assert second
            assert endname
            assert kafedra in Mixim.kafedra
            assert degree in Mixim.degree

    def test_dicts_iterates_each_query_char(self, vk_session_mocks):
        vk_session_mocks["api"].users.search.return_value = {
            "items": [{"first_name": "Павел", "last_name": "Николаев"}]
        }
        table = genTable(dicts="аб")
        rows = table._genTable__gen(5)
        assert len(rows) == 2
        assert vk_session_mocks["api"].users.search.call_count == 2

    def test_empty_search_results(self, vk_session_mocks):
        vk_session_mocks["api"].users.search.return_value = {"items": []}
        table = genTable(dicts="г")
        assert list(table.createStudent()) == []
        assert list(table.createTeachers(3)) == []
