"""Contract tests for the Python <-> C++ bridge (compact_v1 over ZeroMQ).

tests/contract/compact_v1.json holds golden requests and a golden reply. Both
sides are checked against it:

- Python: ArgosEnv and ZMQClient talk to a fake simulator (a ZeroMQ REP socket
  answering with the golden reply) and must send exactly the golden requests.
- C++: the controller must handle every action of the contract, and a real
  ARGoS (integration job) must answer with replies shaped like the golden one.
"""

import json
import re
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import zmq

from margos.argos_zoo import ArgosEnv
from margos.argos_zoo.zmq_client import ZMQClient
from margos.utils.plugins import plugin_paths

REPO_ROOT = Path(__file__).parent.parent
CONTRACT = json.loads(
    (Path(__file__).parent / "contract" / "compact_v1.json").read_text()
)
SCENARIO = REPO_ROOT / "experiments" / "scenarios" / "footbot_aggregation.argos"


def assert_reply_matches_contract(reply: dict[str, Any], num_agents: int) -> None:
    """A reply has the golden reply's structure, with num_agents agents."""
    golden = CONTRACT["reply"]["observations"]
    assert reply.keys() == CONTRACT["reply"].keys()
    observations = reply["observations"]
    assert observations.keys() == golden.keys()
    assert observations["schema"] == CONTRACT["schema"]
    assert observations["agents"] == [f"robot_{i}" for i in range(num_agents)]
    assert len(observations["proximity"]) == num_agents
    for readings in observations["proximity"]:
        assert len(readings) == CONTRACT["proximity_readings"]
        assert all(isinstance(r, float | int) and 0.0 <= r <= 1.0 for r in readings)
    assert len(observations["position"]) == num_agents
    for position in observations["position"]:
        assert len(position) == 3
        assert all(isinstance(c, float | int) for c in position)


# --- Python side ------------------------------------------------------------


class FakeSimulator:
    """A ZeroMQ REP server that records requests and answers with the golden reply."""

    def __init__(self) -> None:
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.REP)
        self.port = self.socket.bind_to_random_port("tcp://127.0.0.1")
        self.requests: list[dict[str, Any]] = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def _serve(self) -> None:
        poller = zmq.Poller()
        poller.register(self.socket, zmq.POLLIN)
        while not self._stop.is_set():
            if poller.poll(50):
                self.requests.append(self.socket.recv_json())
                self.socket.send_json(CONTRACT["reply"])

    def close(self) -> None:
        self._stop.set()
        self._thread.join()
        self.socket.close(0)
        self.context.term()


@pytest.fixture
def simulator() -> Iterator[FakeSimulator]:
    fake = FakeSimulator()
    yield fake
    fake.close()


@pytest.fixture
def env(
    simulator: FakeSimulator, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ArgosEnv]:
    """An ArgosEnv whose 'simulator' is the fake one."""

    def connect(self: ArgosEnv) -> None:
        self.client = ZMQClient(port=str(simulator.port), timeout_ms=2000)

    monkeypatch.setattr(ArgosEnv, "_launch_simulator", connect)
    environment = ArgosEnv(
        argos_file=str(SCENARIO), port=simulator.port, startup_delay=0.0, quiet=True
    )
    yield environment
    environment.close()


def test_python_sends_the_contract_requests(
    env: ArgosEnv, simulator: FakeSimulator
) -> None:
    env.reset()
    env.step({"robot_0": "forward", "robot_1": 0})  # logical name and action index
    assert simulator.requests[:2] == [
        CONTRACT["requests"]["reset"],
        CONTRACT["requests"]["step"],
    ]


def test_python_decodes_the_contract_reply(env: ArgosEnv) -> None:
    observations, _ = env.reset()
    golden = CONTRACT["reply"]["observations"]
    assert env.agents == golden["agents"]
    for i, agent in enumerate(golden["agents"]):
        np.testing.assert_allclose(
            observations[agent]["proximity"], golden["proximity"][i]
        )
        np.testing.assert_allclose(
            observations[agent]["position"], golden["position"][i]
        )


def test_python_actions_are_the_contract_actions(env: ArgosEnv) -> None:
    assert sorted(env._action_name_to_command.values()) == sorted(CONTRACT["actions"])


def test_golden_reply_matches_its_own_contract() -> None:
    assert_reply_matches_contract(CONTRACT["reply"], num_agents=2)


# --- C++ side ---------------------------------------------------------------


def test_cpp_controller_handles_the_contract_actions() -> None:
    source = (
        REPO_ROOT / "argos_plugins" / "controllers" / "my_ipc_controller.cpp"
    ).read_text()
    handled = re.findall(r'm_sCurrentAction == "(\w+)"', source)
    assert sorted(handled) == sorted(CONTRACT["actions"])


def test_cpp_loop_functions_handle_the_contract_commands() -> None:
    source = (
        REPO_ROOT / "argos_plugins" / "loop_functions" / "zoo_loop_functions.cpp"
    ).read_text()
    assert f'"{CONTRACT["schema"]}"' in source
    for command in ("reset", "close"):
        assert f'cmd == "{command}"' in source


@pytest.mark.argos
def test_cpp_replies_match_the_contract(tmp_path: Path) -> None:
    controller, loop_fn = plugin_paths()
    scenario = tmp_path / "scenario.argos"
    scenario.write_text(
        SCENARIO.read_text()
        .replace("MARGOS_CONTROLLER_LIB", str(controller.resolve()))
        .replace("MARGOS_LOOP_LIB", str(loop_fn.resolve()))
    )
    env = ArgosEnv(
        argos_file=str(scenario), max_steps=50, quiet=True, startup_delay=3.0
    )
    replies: list[dict[str, Any]] = []
    send_command = env.client.send_command

    def record(
        command: str, payload: dict[str, Any] | None = None, retries: int = 1
    ) -> Any:
        reply = send_command(command, payload, retries)
        replies.append(reply)
        return reply

    env.client.send_command = record  # type: ignore[method-assign]
    try:
        env.reset(seed=7)
        start = np.array([env._last_positions])
        for _ in range(10):
            env.step(dict.fromkeys(env.agents, "stop"))
        stopped = np.array([env._last_positions])
        for _ in range(10):
            env.step(dict.fromkeys(env.agents, "forward_speed"))
        moved = np.array([env._last_positions])
    finally:
        env.close()

    for reply in replies:
        assert_reply_matches_contract(reply, num_agents=len(env.possible_agents))
    # The C++ side applies the actions: stop keeps the robots still, forward moves them
    np.testing.assert_allclose(stopped, start, atol=1e-6)
    assert np.linalg.norm(moved - stopped, axis=-1).min() > 0.01
