# Reference notes (fetched from tutorial page, not a literal source file)

Source: https://neurorobotics.net/Documentation/legacy/nrp/modules/ExDBackend/hbp_nrp_backend/tutorials/state_machines.html

## Core State Machine Structure

```python
import smach
import hbp_nrp_excontrol.nrp_states as states

sm = smach.StateMachine(
    outcomes=['FINISHED', 'ERROR', 'CONDITION_PREEMPTED',
              'ACTION_PREEMPTED', 'ACTION_ERROR'])

with sm:
    smach.StateMachine.add('STATE_NAME',
                           states.SomeState(),
                           {'outcome': 'NEXT_STATE'})
```

Key pattern: state machines are conventionally named `sm` or `state_machine`.

## Common State Types & API Usage

| State Type | Purpose | Example |
|-----------|---------|---------|
| `WaitToClockState(seconds)` | Monitor simulation time | `states.WaitToClockState(30)` |
| `MonitorSpikeRateState(topic, callback)` | Monitor neural activity | Accepts callback returning boolean |
| `SetMaterialColorServiceState(object, body, material, color)` | Change visual properties | Service-based state |
| `ClientLogState(message)` | Debug logging | Triggers client-visible logs |
| `WaitForClientLogState(string)` | Monitor log messages | Case-sensitive matching |

## Concurrency Container Pattern

```python
sm = smach.Concurrence(
    outcomes=['FINISHED', 'ERROR'],
    outcome_map={'FINISHED': {'STATE_A': 'invalid',
                              'STATE_B': 'invalid'}})
```

## Object Manipulation States

- `ModelSpawnServiceState`: dynamic object creation with geometry/position parameters
- `ModelDestroyServiceState`: remove objects by name
- `SetModelServiceState`: modify position, rotation, scale

These patterns utilize SMACH's callback interface (`@smach.cb_interface`) for custom logic implementation.
