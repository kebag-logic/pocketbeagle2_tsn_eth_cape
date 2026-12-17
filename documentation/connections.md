# Schematic Connections — PocketBeagle 2 ↔ DP83867 Ethernet Cap

## Scope

Detailed information about the connections between the PocketBeagle 2 (AM62x, "CPU"),
the DP83867 gigabit PHY ("PHY") and the RJ45 magjack. Net names follow
[naming_convention.md](naming_convention.md).

**This file describes rev C** (DP83867CRRGZR, HanRun HR911130A, crystal). The MDI,
clocking, strap/LED and power sections were rewritten on 2026-12-17; the reasons are in
[revc_respin.md](revc_respin.md). Pin numbers are those of the VQFN-48 package, see
[U2-DP83867CRRGZR_pin_out.md](U2-DP83867CRRGZR_pin_out.md).

## RGMII (CPU ↔ PHY)

- 12 signals: `RGMII_TD0..3_CPU_to_PHY`, `RGMII_TX_CLK_CPU_to_PHY`,
  `RGMII_TX_CTRL_CPU_to_PHY`, `RGMII_RD0..3_PHY_to_CPU`, `RGMII_RX_CLK_PHY_to_CPU`,
  `RGMII_RX_CTRL_PHY_to_CPU` — routed on the PocketBeagle 2 RGMII2 header pins.
- Every RGMII line has a **22R series resistor** (R8–R19) placed near the driver end.
- Skew/length matching is enforced by the custom DRC rules
  (`pocketbeagle2_ethernet_cap.kicad_dru`) via the net classes **RGMII_TX** and
  **RGMII_RX** (3 mm window). The classes are defined in the project settings; the rev A
  board carried the internal PHY RGMII delay (flight-time matching still open, see
  rev A commit history).

## MDI (PHY ↔ RJ45)

- `MDI0..3_PHY_RJ45_P/_N` — four differential pairs, connected **directly** from the
  PHY to J1 (HanRun HR911130A): the magnetics and the 4 × 75R + 1 nF / 2 kV termination
  are inside the jack.
- J1 is on the bottom side, so its pin row is mirrored. The pairs are wired A↔D, B↔C
  with P and N swapped; the PHY's RJ45 mirror mode and polarity correction undo it:

  | PHY pair | Net | J1 pins (P, N) | Jack pair |
  |---|---|---|---|
  | A (U2.1, U2.2) | MDI0 | 9, 8 | MD3 |
  | B (U2.4, U2.5) | MDI1 | 6, 5 | MD2 |
  | C (U2.7, U2.8) | MDI2 | 7, 4 | MD1 |
  | D (U2.10, U2.11) | MDI3 | 3, 2 | MD0 |

- J1 pin 1 is the common centre tap of the four PHY-side windings: C4 (100n) to GND.
- J1 pin 10 (internal termination) and both shield tabs are on the sheet-local net
  `CHASSIS`, tied to GND through R29 (1M) in parallel with C36 (4n7, 2 kV).

## MDIO (CPU ↔ PHY)

- `MDIO_MDC_CPU_PHY`, `MDIO_DIO_CPU_PHY` — shared management bus, participants listed
  per convention (no direction encoded). Pull-ups: R20/R21 (2.2K to `VDD_3V3`).
  PHY address 0.

## Clocking

- X1 (25 MHz crystal, 12 pF load, ±10 ppm, own `oscillator` sheet) sits between
  `XI_PHY_XTAL` (U2.15) and `XO_PHY_XTAL` (U2.14), with C14 and C18 (15 pF) to GND.
  Both nets are passive and carry no direction. No series resistor, no test point.
- PHY `CLK_OUT` (U2.18) is not connected. It outputs 25 MHz after reset; switch it off
  in the device tree.

## Reset / Interrupt / Straps / LEDs

- `RESET_N_CPU_to_PHY`: CPU GPIO → PHY RESET_N (U2.43).
- `INT_PWDN_N_CPU_PHY`: dual-function open-drain INT/PWDN (U2.44) — bidirectional by
  protocol, so participants are listed without direction. Pull-up R24 (2.2K).
- `STRAP_RX_CTRL_PHY` (U2.38): R30 5K76 to `VDD_3V3`, R7 2K49 to GND = strap mode 3
  (auto-negotiation on). R12 is the RGMII series resistor on the same pin.
- `LED0_PHY` (U2.47): R31 5K76 to `VDD_3V3`, R32 2K49 to GND = strap mode 3 (RJ45
  mirror mode on).
- All other strap pins are open (mode 1): PHY address 0, 2.0 ns internal RGMII delay on
  TX and RX. The VQFN-48 package has no RX_D7 strap.
- `RBIAS` (U2.12): R22 = 11K 1% to GND.
- Jack LEDs, driven directly by the PHY (active high):
  `LED0_PHY` → R23 470R → `LED_LINK_PHY_to_RJ45` → J1.11 (green anode), J1.12 to GND;
  `LED2_PHY` (U2.45) → R27 470R → `LED_ACT_PHY_to_RJ45` → J1.14 (yellow anode), J1.13
  to GND. `LED_1` (U2.46) is not used.

## io sheet — PocketBeagle host + stacking headers

U1 (PocketBeagle 2) and the two 18x02 (36-pin) pass-through headers live on the `io`
sheet. Every PB2 IO is routed 1:1 to J2/J3 as **sheet-local nets** so the PB2 + cap
stack can sit on top of (or under) other modules:

- **J2** mirrors P1 (header pin k = U1 pin k), **J3** mirrors P2 (header pin k =
  U1 pin 36+k). Pin numbering follows the PB2 zigzag convention.
- Signals used by the cap (RGMII, MDIO, reset/interrupt, `VDD_3V3`) leave `io` as
  **hierarchical ports** to the root block diagram, and also pass through to J2/J3 - a
  stacked module sees them and must not drive them.
- All other pins carry their PB2 pin-function net names (`GPIO47`, `I2C2_SDA`,
  `UART0_TX`, `SPI0_MOSI`, `MCASP2_ACLKX`, `AIN5`, ...). The former audio PMOD
  circuitry (rev A) was removed; the MCASP/TIMER/EXT_REFCLK pins are now plain
  pass-through.
- `PWR_FLAG`s mark the power-input rails a stacked module may legally drive:
  `VIN`, `USB1_VIN`, `BAT_VIN`, `AIN_VREF_P`, `AIN_VREF_N`.

## Power tree

```
PocketBeagle 2 VDD_3V3 (P1.14/P2.23 rails)
├── PHY VDDIO (3x), pull-ups, strap dividers
├── ldo_2v5: U4 TLV73325PDBVR -> VDD_2V5 -> PHY VDDA2P5 (2x)
└── ldo_1v1: U3 TLV73311PDBVR -> VDD_1V1 -> PHY VDD1P0 (4x, core)
```
Each LDO sheet: 1u in + 1u out + 100n input decoupling, EN tied to input rail,
test points on input and output rails. PHY VDDA1P8 is left open (two-supply mode).

## Net rename map (rev A → current)

| rev A | current |
|---|---|
| RGMII_TD0..3 | RGMII_TD0..3_CPU_to_PHY |
| RGMII_TX_CLK / TX_CTRL | RGMII_TX_*_CPU_to_PHY |
| RGMII_RD0..3 / RX_CLK / RX_CTRL | RGMII_*_PHY_to_CPU |
| MDIO0_MDC / MDIO_MDC | MDIO_MDC_CPU_PHY |
| MDIO0_DIO / MDIO_DIO | MDIO_DIO_CPU_PHY |
| RESET_N / RST_N | RESET_N_CPU_to_PHY |
| INT_N/PWRDN_N / INT_PWDN_N | INT_PWDN_N_CPU_PHY |
| X_IN | CLK_25M_OSC_to_PHY |
| MD0..3_P/N | MDI0..3_PHY_RJ45_P/N |
| LED0/1/2 | LED0..2_PHY_to_Q1..3 |
| RX_CTRL / RX_D7 (straps) | STRAP_RX_CTRL_PHY / STRAP_RX_D7_PHY |
| 1V1 / 2V5 / 3V3 (hier) | VDD_1V1 / VDD_2V5 / VDD_3V3 |
| BCLK / LRCK / PMOD* / MCLK* (audio, removed) | MCASP2_ACLKX / MCASP2_AFSX / MCASP2_AXR0/1 / MCASP_AXR12/13 / TIMER_IO0/1 / EXT_REFCLK1 (plain pass-through) |

Rev B → rev C:

| rev B | rev C |
|---|---|
| CLK_25M_OSC_to_PHY | XI_PHY_XTAL, XO_PHY_XTAL |
| LED0..2_PHY_to_Q1..3 | LED0_PHY, LED2_PHY, LED_LINK_PHY_to_RJ45, LED_ACT_PHY_to_RJ45 |
| STRAP_RX_D7_PHY | removed |
| Net-(J1-VCC) | Net-(J1-CT), CHASSIS |

Known accepted ERC warnings: local rail labels intentionally share the global
`VDD_*` names inside child sheets (`same_local_global_label`, 3x) — connectivity is
via hierarchical pins and was netlist-verified against rev A.
