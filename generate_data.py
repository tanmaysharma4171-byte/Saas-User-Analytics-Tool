"""
generate_data.py
Generates synthetic raw data for the SaaS analytics pipeline:
  - users.csv          (signup event + channel/UTM)
  - events.csv          (login, feature_used, subscription_created/cancelled)
  - subscriptions.csv   (billing / MRR records, Stripe-style)

Design goal: realistic differences between channels so the final
"which channel should we invest in" narrative has real signal to find.
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # reproducible runs

N_USERS = 500
START_DATE = datetime(2026, 1, 1)
MONTHS = 3
END_DATE = START_DATE + timedelta(days=30 * MONTHS)

# Each channel has its own signup share, activation rate, paid-conversion rate,
# monthly churn rate, and rough CAC ($ spent to acquire one user).
# These differences are what the dashboard/narrative should surface.
CHANNELS = {
    "Organic":      {"share": 0.30, "activation": 0.65, "paid_conv": 0.35, "churn": 0.04, "cac": 5},
    "Paid Search":  {"share": 0.25, "activation": 0.55, "paid_conv": 0.30, "churn": 0.07, "cac": 45},
    "Paid Social":  {"share": 0.20, "activation": 0.40, "paid_conv": 0.18, "churn": 0.10, "cac": 60},
    "Referral":     {"share": 0.15, "activation": 0.75, "paid_conv": 0.45, "churn": 0.03, "cac": 15},
    "Email":        {"share": 0.10, "activation": 0.50, "paid_conv": 0.25, "churn": 0.06, "cac": 10},
}

PLANS = {
    "Starter": 15,
    "Pro": 49,
    "Business": 99,
}

FEATURES = ["dashboard", "reports", "integrations", "team_invite", "export_data"]


def weighted_channel():
    r = random.random()
    cum = 0
    for ch, cfg in CHANNELS.items():
        cum += cfg["share"]
        if r <= cum:
            return ch
    return "Organic"


def random_signup_date():
    day_offset = random.randint(0, 30 * MONTHS - 1)
    return START_DATE + timedelta(days=day_offset, seconds=random.randint(0, 86399))


def main():
    users = []
    events = []
    subscriptions = []

    event_id = 1
    sub_id = 1

    for user_id in range(1, N_USERS + 1):
        channel = weighted_channel()
        cfg = CHANNELS[channel]
        signup_date = random_signup_date()

        users.append({
            "user_id": user_id,
            "signup_date": signup_date.isoformat(),
            "channel": channel,
            "cac_usd": cfg["cac"],
        })

        # signup event
        events.append({
            "event_id": event_id, "user_id": user_id, "event_name": "signup",
            "event_timestamp": signup_date.isoformat(), "feature_name": "",
        })
        event_id += 1

        # activation: did they use a core feature within 7 days?
        activated = random.random() < cfg["activation"]
        if activated:
            activation_delay = timedelta(hours=random.randint(1, 24 * 7))
            act_time = signup_date + activation_delay
            events.append({
                "event_id": event_id, "user_id": user_id, "event_name": "feature_used",
                "event_timestamp": act_time.isoformat(),
                "feature_name": random.choice(FEATURES),
            })
            event_id += 1

            # ongoing logins/usage for engaged users, tapering by churn risk
            n_logins = random.randint(3, 25)
            for _ in range(n_logins):
                login_offset = timedelta(days=random.randint(0, 30 * MONTHS - 1))
                login_time = signup_date + login_offset
                if login_time <= END_DATE:
                    events.append({
                        "event_id": event_id, "user_id": user_id, "event_name": "login",
                        "event_timestamp": login_time.isoformat(), "feature_name": "",
                    })
                    event_id += 1
                    if random.random() < 0.4:
                        events.append({
                            "event_id": event_id, "user_id": user_id, "event_name": "feature_used",
                            "event_timestamp": login_time.isoformat(),
                            "feature_name": random.choice(FEATURES),
                        })
                        event_id += 1

        # paid conversion: only activated users convert (realistic activation->paid funnel)
        if activated and random.random() < cfg["paid_conv"]:
            plan = random.choices(list(PLANS.keys()), weights=[0.5, 0.35, 0.15])[0]
            mrr = PLANS[plan]
            sub_start = signup_date + timedelta(days=random.randint(0, 10))

            events.append({
                "event_id": event_id, "user_id": user_id, "event_name": "subscription_created",
                "event_timestamp": sub_start.isoformat(), "feature_name": "",
            })
            event_id += 1

            # simulate month-by-month churn risk after subscribing
            churn_date = None
            months_active = 0
            cursor = sub_start
            while cursor + timedelta(days=30) <= END_DATE:
                cursor += timedelta(days=30)
                months_active += 1
                if random.random() < cfg["churn"]:
                    churn_date = cursor
                    break

            if churn_date:
                events.append({
                    "event_id": event_id, "user_id": user_id, "event_name": "subscription_cancelled",
                    "event_timestamp": churn_date.isoformat(), "feature_name": "",
                })
                event_id += 1

            subscriptions.append({
                "subscription_id": sub_id,
                "user_id": user_id,
                "plan": plan,
                "mrr_usd": mrr,
                "start_date": sub_start.isoformat(),
                "end_date": churn_date.isoformat() if churn_date else "",
                "status": "cancelled" if churn_date else "active",
            })
            sub_id += 1

    # write CSVs
    with open("raw/users.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["user_id", "signup_date", "channel", "cac_usd"])
        w.writeheader()
        w.writerows(users)

    with open("raw/events.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["event_id", "user_id", "event_name", "event_timestamp", "feature_name"])
        w.writeheader()
        w.writerows(events)

    with open("raw/subscriptions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["subscription_id", "user_id", "plan", "mrr_usd", "start_date", "end_date", "status"])
        w.writeheader()
        w.writerows(subscriptions)

    print(f"Generated {len(users)} users, {len(events)} events, {len(subscriptions)} subscriptions")


if __name__ == "__main__":
    main()
