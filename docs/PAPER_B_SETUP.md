# Paper B setup: multi-agent BI-L-INA on the networks of Darmoul et al. (2017)

## Networks (`manet/netbuild.py`, `network/N1.*`, `network/N2.*`)
* N1 corridor (TRC 2017 Fig. 7): one east-west arterial crossed by three north-south roads, 3 signalised
  intersections J00-J02, 8 entries. All links 400 m (TRC 2017 Sec. 7 gives 400-m approaches), so the
  arterial is 1.6 km between boundary nodes (the 2017 paper quotes 2 km for the VISSIM model).
* N2 grid (TRC 2017 Fig. 8): two arterials x three cross roads, 6 intersections, 10 entries.
* Intersection = Paper A geometry: two lanes per approach (right only / shared straight+left), split
  phasing, 3 s yellow + 2 s all-red.

## Demand and disturbances (`manet/scenarios.py`)
* Rates of TRC 2017 Tables 1-2 in veh/h per entry, scaled by the Paper A calibration factor 0.8.
* Routes: random walk with turn shares L/S/R = 0.2/0.5/0.3 at every intersection.
* TRC approach labels on the corridor: J00 = A1 N, A2 E, A3 S, A4 W; J01 = A5-A8; J02 = A9-A12.
  Entries A1, A3, A4, A5, A7, A9, A10, A11 = N0, S0, W0, N1, S1, N2, E0, S2 (order of Table 1 columns).
* Blocking "A1, A3, A4, A5, A7, A8, A9, A11, A12" = N, S, W approaches of every intersection. An incident
  = the vehicle about to reach the stop line of a blocked lane stops there (TraCI setStop) until the end
  of the blocking. Table 2 writes "all approaches" for S3/S4; closing every approach freezes the network
  and makes all controllers identical, so S3/S4 use the N/S/W pattern of the learning scenarios.

| Scenario | Net | Duration | Demand (veh/h per entry, x0.8) | Disturbance |
|---|---|---|---|---|
| L1-L4 | N1 | 2000/5600/1800/5200 s | TRC Table 1 | L3/L4: N,S,W approaches blocked 200 / 1000 s |
| S1 | N1 | 6 h | 1200 | - |
| S2 | N1 | 6 h | 1800 | - |
| S3 | N1 | 6 h | 1800 | N,S,W approaches of all 3 intersections blocked 1-3 h |
| S4 | N2 | 8.25 h | 1800 | N,S,W approaches of all 6 intersections blocked 900-8100 s |
| S5 (new) | N1 | 3 h | 1200 | shared lane of the internal link J00->J01 closed 1-2 h (spillback into J00) |
| S6 (new) | N1 | 3 h | 900, eastbound entry 1800, westbound 600 | tidal demand |
| S7 (new) | N2 | 3 h | 1200 | +30 % demand surge 1-2 h |

## Calibration check against the VISSIM results of TRC 2017 (FX controllers, seed 0)
`results/paperB/calib_fx.log`. Mean delay of vehicles that entered (s), SUMO x0.8 vs VISSIM:
| | S1 SUMO | S1 VISSIM | S2 SUMO | S2 VISSIM | S3 SUMO | S3 VISSIM |
|---|---|---|---|---|---|---|
| FX(120) | 824 | 727 | 903 | 710 | 1162 | 1040 |
| FX(240) | 648 | 756 | 786 | 758 | 1012 | 1075 |
Within about +-15 % except FX(120) in S2 (+27 %); the Paper A factor 0.8 is kept. The demand is
oversaturated in every test scenario, as in 2017 (about 27 % of the generated vehicles left the VISSIM
network in S1). Vehicles that left the network and delay per generated vehicle (incl. waiting to enter)
are therefore both reported. SUMO teleports a vehicle that has not moved for 600 s (gridlock guard);
the number of teleports is reported for every run.

## Multi-agent environment (`manet/env.py`)
Each intersection is an Agent with the Paper A observation API (virtual lane names A1..A4 = from
N, E, S, W), so all Paper A controllers, strategies and DRL features run unchanged at every node.
Agents act asynchronously (own green/yellow/all-red timers).
