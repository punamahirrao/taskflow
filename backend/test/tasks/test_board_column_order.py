from test.projects import base

from tasks.models import AgileBoard, BoardColumn


class BoardColumnOrderTests(base.RolesBase):
    def setUp(self):
        super().setUp()
        self.board = AgileBoard.objects.create(
            project=self.project, name="Delivery", board_type="kanban", owner=self.owner
        )
        self.other_board = AgileBoard.objects.create(
            project=self.project,
            name="Other board",
            board_type="kanban",
            owner=self.owner,
        )
        self.client = self.as_user(self.owner)
        self.url = f"/tasks/projects/{self.project.pk}/boards/{self.board.pk}/columns/"
        self.columns = self.client.get(self.url).json()
        self.other_url = (
            f"/tasks/projects/{self.project.pk}/boards/{self.other_board.pk}/columns/"
        )
        self.other_columns = self.client.get(self.other_url).json()

    def test_move_repairs_tied_positions_and_survives_reload(self):
        for column, position in zip(self.columns, (0, 1, 1, 4, 8, 9)):
            BoardColumn.objects.filter(pk=column["id"]).update(position=position)
        selected = self.columns[2]
        response = self.client.patch(
            f"{self.url}{selected['id']}/", {"position": 1}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.content)
        expected = [item["id"] for item in self.columns]
        expected.insert(1, expected.pop(2))
        saved = self.client.get(self.url).json()
        self.assertEqual([item["id"] for item in saved], expected)
        self.assertEqual([item["position"] for item in saved], list(range(len(saved))))
        original_statuses = {item["id"]: item["statuses"] for item in self.columns}
        self.assertEqual(
            {item["id"]: item["statuses"] for item in saved}, original_statuses
        )
        self.assertEqual(self.client.get(self.other_url).json(), self.other_columns)

    def test_move_to_first_and_last_clamps_within_board(self):
        last = self.columns[-1]["id"]
        self.assertEqual(
            self.client.patch(
                f"{self.url}{last}/", {"position": 0}, format="json"
            ).status_code,
            200,
        )
        self.assertEqual(self.client.get(self.url).json()[0]["id"], last)
        self.assertEqual(
            self.client.patch(
                f"{self.url}{last}/", {"position": 999}, format="json"
            ).status_code,
            200,
        )
        saved = self.client.get(self.url).json()
        self.assertEqual(saved[-1]["id"], last)
        self.assertEqual([item["position"] for item in saved], list(range(len(saved))))

    def test_default_project_columns_reorder_without_changing_board_columns(self):
        url = f"/tasks/projects/{self.project.pk}/columns/"
        columns = self.client.get(url).json()
        target = columns[-1]["id"]
        response = self.client.patch(f"{url}{target}/", {"position": 0}, format="json")
        self.assertEqual(response.status_code, 200, response.content)
        saved = self.client.get(url).json()
        self.assertEqual(saved[0]["id"], target)
        self.assertEqual([item["position"] for item in saved], list(range(len(saved))))
        self.assertEqual(self.client.get(self.url).json(), self.columns)
        self.assertEqual(self.client.get(self.other_url).json(), self.other_columns)

    def test_viewers_cannot_reorder_and_invalid_position_does_not_change_order(self):
        url = f"{self.url}{self.columns[0]['id']}/"
        self.assertEqual(
            self.as_user(self.viewer)
            .patch(url, {"position": 3}, format="json")
            .status_code,
            403,
        )
        self.as_user(self.owner)
        self.assertEqual(
            self.client.patch(url, {"position": -1}, format="json").status_code, 400
        )
        self.assertEqual(self.client.get(self.url).json(), self.columns)

    def test_removing_an_empty_default_column_does_not_reorder_boards(self):
        column = BoardColumn.objects.create(
            project=self.project, name="Unused", key="unused", position=20
        )
        response = self.client.delete(
            f"/tasks/projects/{self.project.pk}/columns/{column.pk}/"
        )
        self.assertEqual(response.status_code, 204, response.content)
        self.assertEqual(self.client.get(self.url).json(), self.columns)
        self.assertEqual(self.client.get(self.other_url).json(), self.other_columns)
