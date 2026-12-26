<a id="fischer26e-wire"></a>
<!-- page: /chapters/fischer26e-wire.html | slug: fischer26e-wire -->

```yaml
id: "F.E-WIRE"
title: Fischer 26E — The wiring schematic, the routing and the pin-outs
cluster: FISCHER26
source: /chapters/fischer26e-wire.html
depends_on: ["F.E-SYS", "F.E-ICD", "F.E-LOFT", "F.E-INSTALL"]
related: ["F.E-DWG", "F.E-AJ", "F.E-HARD"]
influences: []
status: reference
trl: 2
owner: "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved."
```

## Fischer 26E — The wiring schematic, the routing and the pin-outs

*Source page:* `/chapters/fischer26e-wire.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-WIRE
*Owner:* Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
*Summary:* The schematic (every run of `sys.HARNESS` between its endpoints), the routing on the pod from `sys.STATIONS`, and a pin-out per connector from `icd.DATA_LINKS`. Computed by `fischer26e_wire.py`; this page is generated from it.

> **KEY TAKEAWAY:** 23 runs, 83 conductors, 179 m of wire, AWG 4..27 plus signal; the loom mass is `sys`'s, not re-derived. The pin names are ASSUMED until the connector parts are chosen (R-WIRE-1): the pin-outs are a layout, not a build document.

Files: `out/wire/Fischer26E - WIRE-01 Schematic.svg`, `out/wire/Fischer26E - WIRE-02 Routing.svg`, `out/wire/Fischer26E - WIRE-03 Pin-outs.md`, `out/wire/Fischer26E - Wiring Index.md`.

### Requirements

- **R-WIRE-1** [programme] Freeze the pin order of every connector (ASSUMED here) in a released harness drawing; the wire list of 26E-WIRE-03 is its input.
- **R-WIRE-2** [sys/programme] An EMC plan: screened pairs for every signal run that shares a loom with the AWG 4 bus or a servo power run; the MANET and C2 coax routed clear of the ESC; bonding of the carbon shell; a bench emissions and susceptibility check before the compass swing (ATP-49).
- **R-WIRE-3** [programme] Clamp stations, bend radii and service loops on the routing drawing; sys's routing factor is a length allowance, not a route.

### Assumptions (not derived or cited)

- pin order and signal naming per run: from icd's protocols; a choice, R-WIRE-1
- connector per run by current class: icd's families: XT90-S bus, XT30 > 5 A, Micro-Fit below, JST-GH signal, SMA coax
- schematic and routing layout: presentation; routes rectilinear as sys sizes them

### Listing
```
FISCHER 26E — LAYER 3 `wire`: THE WIRING DIAGRAM AND THE PIN-OUTS (revision 12)

============================================================================================
0. SUMMARY — the wiring set
============================================================================================
  23 runs from sys.HARNESS drawn, 83 conductors, 179 m of wire, AWG 4..27 power + AWG 26 signal; loom 1.001 kg, bus 1.072 kg

============================================================================================
1. RUNS
============================================================================================
  pack -> ESC signal (BMS enable, sense)                pack -> esc     signal  AWG  26  2.60 m   0.0 A
  pack -> PDU hotel feed                                pack -> pdu     power   AWG  18  0.75 m   6.5 A
  pack BMS sense + heater control                       pack -> pdu     signal  AWG  26  0.75 m   0.0 A
  PDU -> Starlink 48 V (its converter at the PDU)        pdu -> starlink power   AWG  27  0.94 m   0.8 A
  Jetson <-> Starlink Ethernet                        jetson -> starlink signal  AWG  26  0.94 m   0.0 A
  PDU -> gimbal 24 V (cryo cool-down + slew)             pdu -> gimbal  power   AWG  21  1.24 m   4.0 A
  Jetson <-> gimbal Ethernet + control                jetson -> gimbal  signal  AWG  26  1.24 m   0.0 A
  PDU -> Jetson 12 V                                     pdu -> jetson  power   AWG  23  0.30 m   2.3 A
  Jetson <-> FC serial, FC -> ESC signal                  fc -> esc     signal  AWG  26  2.23 m   0.0 A
  PDU -> mast pod L 12 V + data                          pdu -> mast_L  power   AWG  21  2.78 m   1.3 A
  PDU -> mast pod R 12 V + data                          pdu -> mast_R  power   AWG  21  2.78 m   1.3 A
  C2 radio -> mast antenna L (coax)                      pdu -> mast_L  coax    AWG  26  2.78 m   0.0 A
  C2 radio -> mast antenna R (coax)                      pdu -> mast_R  coax    AWG  26  2.78 m   0.0 A
  PDU -> dome mast 24 V + CAN                            pdu -> dome    power   AWG  25  1.71 m   1.6 A
  PDU -> aileron servo L 24 V                            pdu -> ail_L   power   AWG  22  4.31 m   1.5 A
  PDU -> aileron servo R 24 V                            pdu -> ail_R   power   AWG  22  4.31 m   1.5 A
  PDU -> elevator servo 24 V (via boom)                  pdu -> elev    power   AWG  23  3.56 m   1.5 A
  PDU -> rudder servo L 24 V (via boom)                  pdu -> rud_L   power   AWG  22  4.51 m   1.5 A
  PDU -> rudder servo R 24 V (via boom)                  pdu -> rud_R   power   AWG  22  4.51 m   1.5 A
  PDU -> pitot heat 12 V                                 pdu -> pitot   power   AWG  25  1.32 m   1.2 A
  GNSS antenna coax                                       fc -> gnss    coax    AWG  26  0.96 m   0.0 A
  recovery release + pilot-chute firing                  pdu -> rec     signal  AWG  26  2.00 m   0.0 A
  pack -> ESC bus, install's AWG 4 (as built)           pack -> esc     bus     AWG   4  2.47 m  84.7 A

============================================================================================
2. OUTPUTS
============================================================================================
  out/wire/Fischer26E - WIRE-01 Schematic.svg
  out/wire/Fischer26E - WIRE-02 Routing.svg
  out/wire/Fischer26E - WIRE-03 Pin-outs.md
  out/wire/Fischer26E - Wiring Index.md

============================================================================================
REQUIREMENTS
============================================================================================
  R-WIRE-1 [programme] Freeze the pin order of every connector (ASSUMED here) in a released harness drawing; the wire list of 26E-WIRE-03 is its input.
  R-WIRE-2 [sys/programme] An EMC plan: screened pairs for every signal run that shares a loom with the AWG 4 bus or a servo power run; the MANET and C2 coax routed clear of the ESC; bonding of the carbon shell; a bench emissions and susceptibility check before the compass swing (ATP-49).
  R-WIRE-3 [programme] Clamp stations, bend radii and service loops on the routing drawing; sys's routing factor is a length allowance, not a route.

  selfcheck: 33 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * pin order and signal naming per run
      from icd's protocols; a choice, R-WIRE-1
  * connector per run by current class
      icd's families: XT90-S bus, XT30 > 5 A, Micro-Fit below, JST-GH signal, SMA coax
  * schematic and routing layout
      presentation; routes rectilinear as sys sizes them

```
