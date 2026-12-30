.. Written by scripts/generate_requirements_deliveries.py; edit the table there, not this file.

Vehicle control software requirements, delivery 1.0
===================================================

The software requirements for the vehicle control architecture.
Synthetic, derived from no real project.

SRS Brake Control
-----------------

.. swreq:: Cycle of the brake request
   :id: SWR-BRK-001
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The brake request shall be computed and output every 50 ms.

.. swreq:: Braking in the protective state
   :id: SWR-BRK-002
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   While the thermal protection permits protective action only, the brake control shall not request any other brake action.

.. swreq:: Temperature input of the brake control
   :id: SWR-BRK-003
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The brake control shall use the temperature measured at the rear brake as its temperature input.

.. swreq:: Cycle of the temperature measurement
   :id: SWR-BRK-004
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The current temperature of the front brake and of the rear brake shall be made available every 50 ms.

.. swreq:: Temperatures of the individual wheels
   :id: SWR-BRK-005
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   In addition to the brake disc temperature, the temperature measurement shall output a separate brake temperature for each of the four wheels.

.. swreq:: Same measurement software for front and rear
   :id: SWR-BRK-006
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The software that measures the brake temperature shall be usable without modification for both the front and the rear brake.

.. swreq:: No termination of measurement and control
   :id: SWR-BRK-007
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The software for measuring the brake temperature and the software for computing the brake request shall not be terminated or restarted while the control unit is in operation.

.. swreq:: Working memory of the brake control
   :id: SWR-BRK-008
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The brake control software shall not use more than 3072 bytes of RAM.

.. swreq:: Safety classification of the disc temperature
   :id: SWR-BRK-009
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   Wherever the brake disc temperature is exchanged between software components, the signal shall be classified as ASIL B.

.. swreq:: Start value of the brake temperature
   :id: SWR-BRK-010
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   Until the first measured value is available, a defined start value shall be used for the brake temperature.

.. swreq:: Activation of the brake lights
   :id: SWR-BRK-011
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The brake lights shall be switched on no later than 100 ms after the start of a braking action.

.. swreq:: Format of the brake request
   :id: SWR-BRK-012
   :status: approved
   :document: SRS Brake Control
   :rev: 1

   The brake control shall output the brake request as an unsigned 16-bit value.

SRS Thermal Protection
----------------------

.. swreq:: Cycle of the thermal evaluation
   :id: SWR-THP-001
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The thermal protection shall evaluate the brake temperature every 50 ms.

.. swreq:: Permitted brake action at start-up
   :id: SWR-THP-002
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   At start-up, the permitted brake action shall be set to a defined value before the first cyclic evaluation.

.. swreq:: Reduction of the permitted brake action
   :id: SWR-THP-003
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   When the brake temperature exceeds 600 degC, the thermal protection shall reduce the permitted brake action.

.. swreq:: Missing brake temperature
   :id: SWR-THP-004
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   If no new brake temperature has been received for more than 150 ms, the thermal protection shall use a substitute value instead of the last value received.

.. swreq:: Brake temperature outside the valid range
   :id: SWR-THP-005
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   A received brake temperature outside the valid range shall be limited to the nearest limit of that range.

.. swreq:: Protected reception of the brake temperature
   :id: SWR-THP-006
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The thermal protection shall receive the brake disc temperature with end-to-end protection.

.. swreq:: Safety level of the thermal protection
   :id: SWR-THP-007
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The software of the thermal protection shall be developed in accordance with ASIL B.

.. swreq:: Execution time of the evaluation
   :id: SWR-THP-008
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   One evaluation of the thermal protection shall take no longer than 3.5 ms in the worst case.

.. swreq:: Plausibility of the vehicle operating state
   :id: SWR-THP-009
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The thermal protection shall check the received vehicle operating state for plausibility against the brake request.

.. swreq:: Consistency of the derating state
   :id: SWR-THP-010
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The initialization and the cyclic evaluation of the thermal protection shall never access the shared derating state at the same time.

.. swreq:: Content of the thermal status
   :id: SWR-THP-011
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The thermal status shall report the thermal protection state together with the brake temperature on which that state was decided.

.. swreq:: Filtering of the brake temperature
   :id: SWR-THP-012
   :status: approved
   :document: SRS Thermal Protection
   :rev: 1

   The brake temperature shall be filtered before it is compared with the derating thresholds.

SRS Diagnostics
---------------

.. swreq:: Buffering of thermal protection events
   :id: SWR-DIA-001
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   The diagnostics shall be able to buffer at least four received thermal protection events until they are processed.

.. swreq:: Processing on reception of an event
   :id: SWR-DIA-002
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   The reception of a thermal protection event shall trigger its processing in the diagnostics.

.. swreq:: No event processing in sleep mode
   :id: SWR-DIA-003
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   Thermal protection events shall not be processed while the control unit is in sleep mode.

.. swreq:: Storing without waiting
   :id: SWR-DIA-004
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   After starting to store a snapshot in non-volatile memory, the event processing shall continue without waiting for the write operation to finish.

.. swreq:: Result of storing a snapshot
   :id: SWR-DIA-005
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   When the write operation for a snapshot has ended, it shall be recorded whether the snapshot was stored.

.. swreq:: Content of a diagnostic snapshot
   :id: SWR-DIA-006
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   A snapshot returned by the diagnostic service shall contain the number of samples, the brake temperatures of the four wheels and the counter value at the time it was taken.

.. swreq:: Simultaneous snapshot requests
   :id: SWR-DIA-007
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   A request for a snapshot shall be served even if an earlier request is still being processed.

.. swreq:: Common thermal states
   :id: SWR-DIA-008
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   The thermal protection and the diagnostics shall both distinguish exactly the thermal states normal, derated and protective.

.. swreq:: Termination of the diagnostics
   :id: SWR-DIA-009
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   It shall be possible to terminate the diagnostic software while the rest of the software continues to run.

.. swreq:: Recorded state before the first event
   :id: SWR-DIA-010
   :status: approved
   :document: SRS Diagnostics
   :rev: 1

   As long as no thermal protection event has occurred since start-up, the diagnostics shall hold normal as the last thermal state.

SRS Driver Information
----------------------

.. swreq:: Cycle of the vehicle state
   :id: SWR-DRV-001
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The vehicle operating state and the vehicle speed shall be updated every 100 ms.

.. swreq:: Range and resolution of the vehicle speed
   :id: SWR-DRV-002
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The vehicle speed shall be output in the range from 0 to 300 km/h with a resolution of 0.01 km/h.

.. swreq:: Vehicle operating states
   :id: SWR-DRV-003
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The software shall distinguish whether the vehicle is switched off, powered and stationary, or being driven.

.. swreq:: Refresh of the thermal display
   :id: SWR-DRV-004
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The thermal status shown to the driver shall be refreshed every 100 ms.

.. swreq:: Age of the displayed brake temperature
   :id: SWR-DRV-005
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The brake temperature shown to the driver shall not be older than 200 ms.

.. swreq:: Source of the distance travelled
   :id: SWR-DRV-006
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   The instrument cluster shall take the distance travelled from the odometer signal of the platform.

.. swreq:: Thermal status before the first reception
   :id: SWR-DRV-007
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   Until it has received a thermal status for the first time, the instrument cluster shall assume the normal state and a brake temperature of 20 degC.

.. swreq:: Snapshot at each display update
   :id: SWR-DRV-008
   :status: approved
   :document: SRS Driver Information
   :rev: 1

   At each update of the thermal display, the latest brake temperature snapshot shall be requested from the diagnostics.

BL-SHOWCASE-001
---------------

.. swreq:: Provide typed context signals
   :id: REQ_SHOWCASE_BASELINE_001
   :status: approved
   :document: BL-SHOWCASE-001
   :rev: 3

   The architecture provides typed context signals for the showcase.

.. swreq:: Provide diagnostic and display endpoints
   :id: REQ_SHOWCASE_BASELINE_002
   :status: approved
   :document: BL-SHOWCASE-001
   :rev: 2

   The architecture provides diagnostic and display endpoints for the showcase.

Requirements without a document
-------------------------------

.. swreq:: Authenticity of software updates
   :id: SWR-GEN-001
   :status: approved
   :rev: 1

   A software update shall be installed only if its digital signature has been verified successfully.

.. swreq:: Order within the brake cycle
   :id: SWR-GEN-002
   :status: approved
   :rev: 1

   In every 50 ms cycle, the brake temperatures shall be measured first, then the thermal protection shall be evaluated, and then the brake request shall be computed.

.. swreq:: Restart of vehicle state and display
   :id: SWR-GEN-003
   :status: approved
   :rev: 1

   The vehicle state software and the instrument cluster software shall each support being terminated and restarted while the control unit is in operation.

.. swreq:: Working memory of diagnostics and display
   :id: SWR-GEN-004
   :status: approved
   :rev: 1

   The diagnostic software and the instrument cluster software shall each use no more than 1536 bytes of RAM.

.. swreq:: Brake thermal protection evaluates and publishes
   :id: REQ_SHOWCASE_FEATURE_001
   :status: approved
   :rev: 5

   The brake thermal protection evaluates the brake temperature and publishes the permitted brake action, its status and its events.

.. sgoal:: Prevent brake fade from thermal overload
   :id: REQ_BTP_SAFETY_GOAL
   :status: approved
   :rev: 4
   :safety: D
   :parent: HAZ_BTP_BRAKE_FADE

   Safety goal: the brake system shall not lose braking capability because the brakes overheat. Decomposed into REQ_BTP_DECOMP_MAIN and REQ_BTP_DECOMP_MONITOR, each ASIL B(D). Illustrative.

.. swreq:: Main channel measures the temperature and applies the brake request
   :id: REQ_BTP_DECOMP_MAIN
   :status: approved
   :rev: 2
   :safety: B(D)
   :parent: REQ_BTP_SAFETY_GOAL

   The main channel shall measure the brake temperature and shall apply only the permitted brake action.

.. swreq:: Monitor channel limits the permitted brake action
   :id: REQ_BTP_DECOMP_MONITOR
   :status: approved
   :rev: 2
   :safety: B(D)
   :parent: REQ_BTP_SAFETY_GOAL

   The monitor channel shall reduce the permitted brake action when the brake temperature rises.

.. swreq:: Record thermal protection events
   :id: REQ_BTP_DIAGNOSTICS
   :status: approved
   :rev: 1
   :safety: A

   The diagnostics shall record every thermal protection event and shall store a snapshot in non-volatile memory.

Test cases
----------

.. test:: Brake request processing test
   :id: TC-BRK-001
   :status: approved
   :rev: 1

   Apply a brake request and check that it is processed within one control cycle.

.. test:: Fade derating test
   :id: TC-THP-001
   :status: approved
   :rev: 1

   Heat the brake above the derating threshold and check that the permitted brake action is reduced.

.. only:: swcraft

   Architecture requirements (SWCraft)
   -----------------------------------

   .. needtable::
      :filter: is_external and type in ["arch_req", "arch_spec"]
      :columns: id, title, derived_from as "Derived from", satisfies_back as "Satisfied by", satisfies_unconfirmed_back as "Satisfied by (unconfirmed)"
      :style: table
