"""F-43: /door is accepted for any car from anyone, not only from a "passenger in that car".

Run from the repo root:
    python qa/probes/api/f43_door_any_car.py

Expected (PROJECT_PLAN.md "REST commands" table: /door may be called by the "passenger in that
car"; SRS DOOR-03: the OPEN state lasts the dwell "unless a *permitted* request extends that
interval"): a /door request for a car the caller is not in - here an empty car - is refused,
and a remote client cannot hold a car that is serving a passenger.
"""

from _harness import header
from role_claims import check_d_door_passenger_in_that_car


def main() -> None:
    header("F-43 /door accepted for any car")
    check_d_door_passenger_in_that_car()


if __name__ == "__main__":
    main()
