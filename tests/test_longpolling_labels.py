import pytest

from agent.commands.instance import InstanceCommands


def _labels(path):
    return InstanceCommands._build_traefik_labels(
        None, "acme", "saas_acme", "net", "example.com", longpolling_path=path
    )


def test_bus_route_only_with_a_longpolling_path():
    assert not any("saasbus-" in k for k in _labels(None))
    labels = _labels("/longpolling")
    assert labels["traefik.http.routers.saas-acme.service"] == "saas-acme"
    assert labels["traefik.http.services.saasbus-acme.loadbalancer.server.port"] == "8072"
    assert "PathPrefix(`/longpolling`)" in labels["traefik.http.routers.saasbus-acme.rule"]


def test_unexpected_path_never_reaches_a_rule():
    with pytest.raises(ValueError):
        _labels("/x`) || PathPrefix(`/")


def test_derived_names_cannot_be_another_tenants_router():
    labels = InstanceCommands._build_traefik_labels(
        None,
        "acme",
        "saas_acme",
        "net",
        "example.com",
        redirect_hostnames=["www.example.com"],
        block_xmlrpc=True,
        longpolling_path="/longpolling",
    )
    routers = {k.split(".")[3] for k in labels if k.startswith("traefik.http.routers.")}
    # Every tenant's main router is "saas-<slug>": no other router may start so.
    assert [r for r in routers if r.startswith("saas-")] == ["saas-acme"]
    assert len(routers) == 4
