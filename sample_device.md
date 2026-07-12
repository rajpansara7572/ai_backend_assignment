# Heart Rate Monitor v2.0
This document outlines the safety and functional requirements for the new Heart Rate Monitor.

## Electrical Safety
The device must operate on a maximum of 5V DC power.
If power surges exceed 5.5V, the internal fuse must blow to protect the patient.

## Connectivity
The device must transmit live heart rate data over Bluetooth Low Energy (BLE) at 1Hz frequency.
If the BLE connection drops, the device should store up to 24 hours of data locally.
