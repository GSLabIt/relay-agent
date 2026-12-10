from unittest.mock import MagicMock, patch

import pytest

from agent.commands.instance import InstanceCommands


@pytest.mark.parametrize("start", [None, True, False])
def test_container_is_left_stopped_only_when_asked(tmp_path, start):
    docker = MagicMock()
    params = {
        "slug": "acme",
        "db_name": "odoo_acme",
        "image": "odoo:18",
        "odoo_config_content": "[options]\n",
        "config_container_path": "/etc/odoo/odoo.conf",
        "extra_networks": ["berth_t_acme"],
    }
    if start is not None:
        params["start"] = start
    commands = InstanceCommands(docker, str(tmp_path))
    with (
        patch.object(commands, "_normalize_data_dir_perms"),
        patch.object(commands, "_merge_addon_paths", return_value=[]),
    ):
        commands.provision(params)
    container = docker.containers.create.return_value
    docker.networks.get.return_value.connect.assert_called_once_with(container)
    assert container.start.called is (start is not False)
