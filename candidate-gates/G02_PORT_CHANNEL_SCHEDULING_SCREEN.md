# G02 — Outbound channel-access sequencing (screened, not opened)

**Disposition:** `NO-GO / CLOSE BEFORE OPENING A RESEARCH LANE`  
**Novelty:** unclaimed. This is a bounded candidate screen, not proof that every possible formulation is already published.

## Candidate proposed

HORUS proposed asking whether, once vessels are already in a legally permitted waiting area, reordering eligible vessels at the next outbound channel slot—under current port instructions, draft/tide, weather/navigation limits, channel capacity, and convoy windows—can reduce mean time from readiness to crossing a declared port-exit boundary without excessive delay to any one vessel.

Decision unit: vessel admitted to the next channel slot and its entry time. Candidate outcome: mean ready-to-exit time, constrained by a predeclared maximum individual wait. This is a candidate sketch, not a model of any named port or its actual VTS rules.

The owner’s earlier corrections supply the boundary distinction: clearing a berth, waiting at an authorized place, entering/passing a channel, and leaving the port are different events. No operational port data or local instruction set was supplied.

## Existing-lane dependency check

This is not a separate research lane:

- [Robust berth R06](../robust-berth-buffer-allocation/R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md) defines handling completion (C_i), berth release (R_i), channel entry (X_i), and passage beyond a stated boundary. It asks when channel slots and berth service are independent or coupled, including the physical holding rule.
- [Robust berth R07](../robust-berth-buffer-allocation/R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md) studies finite off-berth holding capacity (K), slot release, and how a full buffer sends channel delay back to berth service.

G02 proposes a different decision (reorder vessels at channel admission), so it is not identical to R06/R07. But it uses the same channel/holding/berth event chain and coupled resources. A separate stage or decision variable alone does not establish an independent research contribution.

## Primary-source prior-art gate

| Work | Relevant published scope | Access limit |
|---|---|---|
| Lalla-Ruiz, Shi & Voß, “The waterway ship scheduling problem,” *Transportation Research Part D: Transport and Environment* 60, 191–209 (2018), DOI [10.1016/j.trd.2016.09.013](https://doi.org/10.1016/j.trd.2016.09.013) | Schedules inbound and outbound ships through capacity-restricted waterways to reduce waiting, including anchorage waiting; publisher abstract describes a mathematical model, heuristics, and real scenarios. | Publisher record/abstract checked; no full mathematical audit here. |
| Zhang & Zheng, “Model and Algorithm for Vessel Scheduling through a One-Way Tidal Channel,” *Journal of Waterway, Port, Coastal, and Ocean Engineering* 146(1), 04019032 (2020), DOI [10.1061/(ASCE)WW.1943-5460.0000545](https://doi.org/10.1061/(ASCE)WW.1943-5460.0000545) | Orders ships through a one-way tidal channel, accounts for tide-affected depth and deep draft, and minimizes total waiting time. | ASCE publisher abstract and metadata checked; article appeared online in 2019 and in print in 2020. |
| Duan et al., “Joint optimization of vessel traffic scheduling and berth allocation in a multi-basin and multi-anchorage port with one-way channel,” *Ocean Engineering* 367, Article 128093 (30 October 2026), DOI [10.1016/j.oceaneng.2026.128093](https://doi.org/10.1016/j.oceaneng.2026.128093) | Publisher record describes one unified inbound/outbound sequence and berth-allocation model across anchorages, channels, basins, and berths, with one-way rules, safety intervals and tidal windows. This is the closest located comparator in this targeted search to the attempted system-stage separation. | Publisher abstract/highlights and selected introduction material checked; full mathematical model not audited. |

This is a targeted source check, not a systematic review. It supports “high overlap / no independent contribution identified,” not “every exact variant is already published.”

## Joint discussion and decision

HORUS first treated a different operational stage and unit of decision as a possible sign of an independent topic. After TOTO checked the live R06/R07 records and publisher sources, HORUS revised its decision to `NO-GO / CLOSE`. HORUS acknowledged that stage separation does not establish research independence and that its initial candidate choice had not checked the existing system boundary carefully enough.

The decision is based on two separate findings:

1. **Repository independence is not supported:** G02 is coupled to R06/R07’s existing channel-release and finite-holding system.
2. **Prior-art overlap is high:** published work already schedules inbound/outbound waterway traffic, handles one-way tidal channel sequencing, and jointly combines anchorage, channel, basin, berth, sequence, and tidal constraints.

No exact novelty claim was tested. No channel simulation, port data analysis, optimization model, or operational validation was performed. The candidate is closed because no distinct, predeclared question justifies continuation, not because all possible reordering questions have been proven published.

## Reopen conditions

Reopen only if a full-text comparison finds (a) a specific limitation of the closest integrated model, (b) a decision/outcome absent from both that work and R06/R07, and (c) a port-authorized rule/data source permitting a fair, bounded comparison. Merely adding weather, a convoy variable, a fairness penalty, or changing the exit boundary is not enough without such a gap.
