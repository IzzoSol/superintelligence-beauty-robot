# Build it: open decisions

The CAD sheet fixes geometry and appearance. These are open builder decisions.

Machine-readable: [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json). Parts that fit these decisions: [parts.md](parts.md).

## Actuator sizing

*NOT IN SHEET.* No torque, speed or gearing figures. The leg-detail panel gives actuator housing envelopes to fit inside (hip actuator 40 × 110 × 40 mm, knee actuator 40 × 120 × 40 mm); arm servo envelopes in this viewer are design extrapolation. Motor and gearbox choice, and whether the 32 major DOF are all powered, are open. The recommended build picks the actuators listed in the table above; you can swap them.

## Materials

*NOT IN SHEET.* Finishes are named (navy shell, polished chrome legs and hands, gold-tone trim, porcelain face) but no structural material, wall thickness or fastener grade is specified. Shell, frame and joint materials are open. The recommended build picks the materials listed in the table above; you can swap them.

## Power

*NOT IN SHEET.* No battery, voltage, capacity, runtime or charging spec, and no wiring / harness routing. Power architecture is entirely open. The recommended build picks the battery pack and power distribution listed in the table above; you can swap them.

## Mass

*NOT IN SHEET.* The sheet states no mass. The ~52 kg figure elsewhere in this viewer is a labelled PROPOSAL, not a sheet value — weigh your build from your own material and actuator choices. Swapping the recommended parts changes the mass.

## Control & electronics

*NOT IN SHEET.* No controller, sensors, encoders or software spec. Balance, gait and joint control strategy are open. The recommended build picks the compute, IMU and encoders listed in the table above; you can swap them.

## Tolerances & fits

*NOT IN SHEET.* Dimensions are scaled design values with no tolerance block. Bearing fits, backlash and print / machining tolerances are open. The recommended build parts do not settle them; the fits are still yours to choose.
