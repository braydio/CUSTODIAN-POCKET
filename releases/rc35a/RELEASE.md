# RC35A — Advanced Logistics (first slice)

Built from exact RC34D source archive. Save schema remains v37.
- Managed fleet dispatch verifies outbound and shortest legal return from the actual delivery perimeter before loading cargo. Failed admission retains stock and retries after 90 ticks. Existing weighted outbound and charge-constrained shortest fallback remain. Dynamic detours and escort energy can still strand vehicles.
- Powered source and destination depots now charge adjacent in-transit vehicles from real surplus, including after delivery. Existing field-service charging and repair remain. No free energy or nighttime solar generation.
- Same-direction following yields on unpaved corridors too; opposite traffic retains abstract passing. Equal-priority iteration alternates by tick parity; higher priority remains first. No hard collision simulation.
- Safe routes use fixed source/destination sector exceptions rather than moving origin; weighted routes penalize risky allowed tiles by four cost units. A newly hostile intermediate sector may require switching policy to recover. No new crossing types.
- Supply UI indicates range/path wait. No new vehicle or artwork families, cargo capacity modules, pool expansion or exact service-load telemetry. These remain follow-up scope.
- Host tests: RC35A admission/cargo, destination charge before and after unloading, night cutoff, unpaved following; RC34D territory/migration and RC34C1 menus before final endpoint refinement; RC34C2 power regression after refinement. Corrected inherited RC34D test's unterminated docstring. Native acceptance, full regression, natural traffic balance and clean rebuild pending.
Clean archive rebuild subsequently verified byte-identical.

