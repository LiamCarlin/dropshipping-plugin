# Liability exclusions

The only filter `/product-hunt` applies. Everything not on this list stays in the results, including products that look saturated, weak or strange — that call belongs to the operator.

These are excluded because the downside isn't a wasted ad spend, it's a lawsuit, a chargeback storm, a customs seizure, or a permanently disabled ad account.

**Edit this file to change what gets filtered. It is the single source of truth for the exclusion.**

---

## Fire, fuel and heat

- Cooking stoves, camp stoves, portable gas burners, anything with an open flame
- Fuel canisters, lighter fluid, firelighters
- Space heaters, electric blankets, heated clothing with mains charging
- Candles sold with a burn claim, wax melters
- Fire pits, grills

*Why: burn injury and fire damage are catastrophic-severity claims, and dropshipped versions carry no certification you can stand behind.*

## Mains electrical

- Anything that plugs into a wall socket without verifiable certification for the destination market
- Extension leads, adapters, chargers, power banks above small capacity
- Anything containing a lithium cell shipped by air without proper declaration

*Why: uncertified mains equipment is a seizure risk at customs and a fire risk in the home.*

## Ingestibles and anything applied inside the body

- Supplements, vitamins, powders, teas, gummies
- Food and drink
- Vapes, e-liquids, nicotine or cannabinoid products
- Anything inserted, swallowed, inhaled or applied to broken skin

*Why: regulated in every market, banned or restricted on every ad platform, and liability is personal-injury scale.*

## Medical and quasi-medical

- Devices making a diagnostic, treatment, cure or prevention claim
- Blood pressure monitors, pulse oximeters, glucose meters, TENS units, thermometers
- Posture, joint, back and knee devices sold on a pain claim
- Hearing aids, contact lenses, anything for the eye
- Red-light or laser therapy above class 1

*Why: the FDA/FTC exposure documented in `../store-build/references/regulated-claims.md`. A wellness framing does not reliably save these.*

## Children and infants

- Car seats, boosters, harnesses
- Cribs, sleep positioners, inclined sleepers, crib bumpers
- Baby carriers, walkers, bath seats
- Toys with small parts, magnets, or button cells a child can reach
- Anything worn or slept in by an infant

*Why: CPSC recall exposure, and the severity ceiling is a dead child.*

## Safety-critical automotive

- Brakes, brake pads, brake lines
- Airbags, seatbelts, steering and suspension components
- Tyres, wheel fasteners
- Anything a vehicle's occupants depend on to survive a crash

*Why: counterfeit and uncertified parts here kill people.*

## Weapons and self-defence

- Knives marketed on a weapon or tactical framing
- Tasers, stun devices, pepper spray, batons
- Anything replicating a firearm, including airsoft and pellet
- Body armour

*Why: import restrictions vary by state and country, and ad platforms reject the whole category.*

## Counterfeit and licensed IP

- Anything bearing a brand mark the operator doesn't own or license
- Character merchandise, sports team goods, music and film properties
- Obvious dupes of a protected design

*Why: platform strike, marketplace ban, and a real path to a cease-and-desist.*

## High-power magnets and small hazards

- Rare-earth magnet sets and desk toys
- Loose button cells
- Water beads

*Why: ingestion cases here are severe, well-documented, and already the subject of recalls.*

---

## Judging an edge case

Ask two questions:

1. **If this product fails, how bad is the worst realistic outcome?** A disappointed customer is fine. A burn, a poisoning, a crash or a dead child is not.
2. **Does a regulator own this category?** If yes, exclude. The regulator table in `../store-build/references/regulated-claims.md` is the reference.

When both answers are benign, **leave it in.** The bias is inclusive — the operator wants to see the set and make their own call. Only genuine physical or legal danger gets cut.

Whatever gets dropped, count it and report the count. Never drop something silently.
