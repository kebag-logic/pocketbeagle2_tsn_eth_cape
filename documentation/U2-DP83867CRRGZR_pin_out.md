# U2 - DP83867CRRGZR pin-out (rev C)

Generated from `KL_PHY:DP83867CRRGZR` (VQFN-48, RGZ). Electrical types as modeled in the
symbol; the last column is the rev C connection, checked against the exported netlist.

| Pin | Name | Type | Rev C connection |
|---|---|---|---|
| 1 | TD_P_A | bidirectional | MDI0_PHY_RJ45_P |
| 2 | TD_M_A | bidirectional | MDI0_PHY_RJ45_N |
| 3 | VDDA2P5 | power_in | VDD_2V5 |
| 4 | TD_P_B | bidirectional | MDI1_PHY_RJ45_P |
| 5 | TD_M_B | bidirectional | MDI1_PHY_RJ45_N |
| 6 | VDD1P0 | power_in | VDD_1V1 |
| 7 | TD_P_C | bidirectional | MDI2_PHY_RJ45_P |
| 8 | TD_M_C | bidirectional | MDI2_PHY_RJ45_N |
| 9 | VDDA2P5 | power_in | VDD_2V5 |
| 10 | TD_P_D | bidirectional | MDI3_PHY_RJ45_P |
| 11 | TD_M_D | bidirectional | MDI3_PHY_RJ45_N |
| 12 | RBIAS | passive | R22 11K to GND |
| 13 | VDDA1P8 | power_in | open (two-supply mode) |
| 14 | XO | output | XO_PHY_XTAL |
| 15 | XI | input | XI_PHY_XTAL |
| 16 | MDC | input | MDIO_MDC_CPU_PHY |
| 17 | MDIO | bidirectional | MDIO_DIO_CPU_PHY |
| 18 | CLK_OUT | output | open (switch off in device tree) |
| 19 | VDDIO | power_in | VDD_3V3 |
| 20 | JTAG_CLK | input | open |
| 21 | JTAG_TDO | output | open |
| 22 | JTAG_TMS | input | open |
| 23 | JTAG_TDI | input | open |
| 24 | VDD1P0 | power_in | VDD_1V1 |
| 25 | TX_D3 | input | RGMII_TD3_CPU_to_PHY via R11 |
| 26 | TX_D2 | input | RGMII_TD2_CPU_to_PHY via R10 |
| 27 | TX_D1 | input | RGMII_TD1_CPU_to_PHY via R9 |
| 28 | TX_D0 | input | RGMII_TD0_CPU_to_PHY via R8 |
| 29 | GTX_CLK | input | RGMII_TX_CLK_CPU_to_PHY via R14 |
| 30 | VDDIO | power_in | VDD_3V3 |
| 31 | VDD1P0 | power_in | VDD_1V1 |
| 32 | RX_CLK | output | RGMII_RX_CLK_PHY_to_CPU via R15 |
| 33 | RX_D0 | output | RGMII_RD0_PHY_to_CPU via R16 (strap open, mode 1) |
| 34 | RX_D1 | output | RGMII_RD1_PHY_to_CPU via R17 |
| 35 | RX_D2 | output | RGMII_RD2_PHY_to_CPU via R18 (strap open, mode 1) |
| 36 | RX_D3 | output | RGMII_RD3_PHY_to_CPU via R19 |
| 37 | TX_CTRL | bidirectional | RGMII_TX_CTRL_CPU_to_PHY via R13 |
| 38 | RX_CTRL | bidirectional | STRAP_RX_CTRL_PHY: RGMII_RX_CTRL_PHY_to_CPU via R12; strap mode 3 (R30 5K76 up, R7 2K49 down) |
| 39 | GPIO_0 | bidirectional | open (strap mode 1) |
| 40 | GPIO_1 | bidirectional | open (strap mode 1) |
| 41 | VDDIO | power_in | VDD_3V3 |
| 42 | VDD1P0 | power_in | VDD_1V1 |
| 43 | RESET_N | input | RESET_N_CPU_to_PHY |
| 44 | INT_PWDN | bidirectional | INT_PWDN_N_CPU_PHY, R24 2K2 pull-up |
| 45 | LED_2 | bidirectional | LED2_PHY -> R27 470R -> jack yellow LED (activity) |
| 46 | LED_1 | bidirectional | open |
| 47 | LED_0 | bidirectional | LED0_PHY -> R23 470R -> jack green LED (link); strap mode 3 (R31 5K76 up, R32 2K49 down) = mirror mode |
| 48 | VDDA1P8 | power_in | open (two-supply mode) |
| 49 | GND | power_in | GND (exposed pad) |

Datasheet: https://www.ti.com/lit/gpn/dp83867cr

The rev B part (HTQFP-64) is in [U2-DP83867IRPAPR_pin_out.md](U2-DP83867IRPAPR_pin_out.md).
