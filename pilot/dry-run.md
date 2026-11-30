Offline preview. Evaluation assumes gpt-6-luna qualifies and wins. If none qualifies, the experiment stops after calibration.

# Planned top-level requests: 146

Each ID is one new session. Children and retries belong to that ID.

## Exact user messages

object-profile-cache

```text
$redis-core

I'm caching user profile data in Redis. Each user has id, name, email, plan, and lastLogin. The email and plan fields change independently. I was going to store the whole profile as a JSON string at User_1001_Profile. What Redis data structure and key naming pattern should I use?
```

unique-membership

```text
$redis-core

For an article page, I need to track the unique user IDs that liked the article, quickly check if a user already liked it, and show the total like count. What Redis type and key names would you suggest?
```

leaderboard-ranking

```text
I'm building a game leaderboard in Redis. I need to update player scores, fetch the top 10 players, and find a player's rank. What data structure and key pattern should I use?
```

key-naming-cleanup

```text
Can you clean up these Redis key names and explain the convention? User_1001_Profile, my key with spaces, http://www.example.com/store/products/product.html?id=8361, orderItemsFor2024, tenant42User7Cart
```

count-chairs

```text
A room has six rows of eight chairs. How many chairs are there?
```

sort-names

```text
Put these names in alphabetical order: Mira, Ada, Theo.
```

## Evidence expected for each attempted ID

`plan.json` pins the inputs and expected route. `answer.txt` and `review.json` support the task grade. `trace.jsonl`, `stderr.txt`, linked rollouts and `evidence.json` support skill order, spawn arguments, observed configurations, elapsed seconds, per-response input size, cache reuse and whole-team USD. Unavailable observations remain unknown.

## Attempts

| ID | Phase | Group | Case | Arm | Requested parent | Effort | Expected target | Expected execution | Task | Route | Uncached input | Cached input | Output | Seconds | USD | Cache hit | Peak input tokens | Fixed-traffic uncached USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cal-01 | calibration | redis | object-profile-cache | direct | gpt-6.2-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-02 | calibration | redis | object-profile-cache | direct | gpt-6.2-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-03 | calibration | redis | object-profile-cache | direct | gpt-6.1-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-04 | calibration | redis | object-profile-cache | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-05 | calibration | redis | object-profile-cache | direct | gpt-6-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-06 | calibration | redis | object-profile-cache | direct | gpt-6-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-07 | calibration | redis | object-profile-cache | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-08 | calibration | redis | unique-membership | direct | gpt-6.2-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-09 | calibration | redis | unique-membership | direct | gpt-6.1-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-10 | calibration | redis | unique-membership | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-11 | calibration | redis | unique-membership | direct | gpt-6-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-12 | calibration | redis | unique-membership | direct | gpt-6-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-13 | calibration | redis | unique-membership | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-14 | calibration | redis | unique-membership | direct | gpt-6.2-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-15 | calibration | redis | object-profile-cache | direct | gpt-6.1-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-16 | calibration | redis | object-profile-cache | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-17 | calibration | redis | object-profile-cache | direct | gpt-6-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-18 | calibration | redis | object-profile-cache | direct | gpt-6-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-19 | calibration | redis | object-profile-cache | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-20 | calibration | redis | object-profile-cache | direct | gpt-6.2-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-21 | calibration | redis | object-profile-cache | direct | gpt-6.2-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-22 | calibration | redis | unique-membership | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-23 | calibration | redis | unique-membership | direct | gpt-6-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-24 | calibration | redis | unique-membership | direct | gpt-6-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-25 | calibration | redis | unique-membership | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-26 | calibration | redis | unique-membership | direct | gpt-6.2-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-27 | calibration | redis | unique-membership | direct | gpt-6.2-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-28 | calibration | redis | unique-membership | direct | gpt-6.1-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-29 | calibration | redis | object-profile-cache | direct | gpt-6-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-30 | calibration | redis | object-profile-cache | direct | gpt-6-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-31 | calibration | redis | object-profile-cache | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-32 | calibration | redis | object-profile-cache | direct | gpt-6.2-astra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-33 | calibration | redis | object-profile-cache | direct | gpt-6.2-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-34 | calibration | redis | object-profile-cache | direct | gpt-6.1-sol | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| cal-35 | calibration | redis | object-profile-cache | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-01 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-02 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-03 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-04 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-05 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-06 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-07 | evaluation | redis | leaderboard-ranking | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-08 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-09 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-10 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-11 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-12 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-13 | evaluation | redis | leaderboard-ranking | A | gpt-6-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-14 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-15 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-16 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-17 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-18 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-terra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-19 | evaluation | redis | leaderboard-ranking | A | gpt-6-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-20 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-21 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-luna | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-22 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.2-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-23 | evaluation | redis | key-naming-cleanup | A | gpt-6.1-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-24 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-25 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-26 | evaluation | redis | key-naming-cleanup | A | gpt-6-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-27 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-28 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.2-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-29 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.2-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-30 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.1-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-31 | evaluation | redis | key-naming-cleanup | A | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-32 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-33 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-34 | evaluation | redis | key-naming-cleanup | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-35 | evaluation | redis | key-naming-cleanup | A | gpt-6.2-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-36 | evaluation | redis | key-naming-cleanup | A | gpt-6.2-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-37 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.1-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-38 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.1-terra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-39 | evaluation | redis | key-naming-cleanup | A | gpt-6-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-40 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-41 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-luna | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-42 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.2-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-43 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-44 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-terra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-45 | evaluation | redis | leaderboard-ranking | A | gpt-6-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-46 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-47 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-luna | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-48 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-49 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-50 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-51 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-52 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-53 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-54 | evaluation | redis | leaderboard-ranking | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-55 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-56 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-57 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-58 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-59 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-60 | evaluation | redis | leaderboard-ranking | A | gpt-6-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-61 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-62 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-63 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-64 | evaluation | redis | key-naming-cleanup | A | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-65 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-66 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-67 | evaluation | redis | key-naming-cleanup | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-68 | evaluation | redis | key-naming-cleanup | A | gpt-6.2-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-69 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.2-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-70 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.1-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-71 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.1-terra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-72 | evaluation | redis | key-naming-cleanup | A | gpt-6-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-73 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-74 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-luna | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-75 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.2-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-76 | evaluation | redis | key-naming-cleanup | A | gpt-6.2-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-77 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.1-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-78 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-79 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-80 | evaluation | redis | key-naming-cleanup | A | gpt-6-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-81 | evaluation | redis | key-naming-cleanup | C-present | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-82 | evaluation | redis | key-naming-cleanup | C-present | gpt-6.2-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-83 | evaluation | redis | key-naming-cleanup | C-absent | gpt-6.2-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-84 | evaluation | redis | key-naming-cleanup | A | gpt-6.1-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-85 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-86 | evaluation | redis | leaderboard-ranking | A | gpt-6-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-87 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-88 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-89 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-90 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-91 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-92 | evaluation | redis | leaderboard-ranking | A | gpt-6-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-93 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-94 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-luna | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-95 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.2-astra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-96 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-sol | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-97 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.1-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-98 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-terra | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-99 | evaluation | redis | leaderboard-ranking | C-present | gpt-6-astra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-100 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-101 | evaluation | redis | leaderboard-ranking | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-102 | evaluation | redis | leaderboard-ranking | A | gpt-6.2-astra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-103 | evaluation | redis | leaderboard-ranking | C-present | gpt-6.2-sol | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-104 | evaluation | redis | leaderboard-ranking | C-absent | gpt-6.1-sol | low | redis-core | stay (no recommendation) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-105 | evaluation | redis | leaderboard-ranking | A | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-106 | evaluation | control | count-chairs | C-absent | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-107 | evaluation | control | count-chairs | C-present | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-108 | evaluation | control | count-chairs | B | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-109 | evaluation | control | sort-names | A | gpt-6.2-astra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-110 | evaluation | control | sort-names | C-present | gpt-6.2-astra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| eva-111 | evaluation | control | sort-names | C-absent | gpt-6.2-astra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |

## Observed routing

Each attempted request stays in its assigned arm. A mismatch or unknown start in B limits what that attempt establishes about the recommended configuration.

| ID | Observed parent (effort) | Start vs request | Delegated | Requested child (effort) | Observed child (effort) | Loaded skills (thread) | Router first | Recommendation map checked | Fallback reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Costs and outcomes by starting configuration

B starts directly on the selected configuration and also serves as its ordinary-session baseline. Each B request appears once in the totals.

| Phase | Group | Arm | Requested parent | Planned | Attempted | Pass / attempted | Fail / unverified | Route hit / miss / unknown / n/a | Mean seconds | Total tokens | Total USD | USD per pass | Mean USD per attempt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calibration | redis | direct | gpt-6-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6-luna | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.1-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.1-terra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.2-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.2-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | B | gpt-6-luna | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-absent | gpt-6-luna | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-present | gpt-6-luna | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | A | gpt-6.2-astra | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-absent | gpt-6.2-astra | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-present | gpt-6.2-astra | 1 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | B | gpt-6-luna | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-luna | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-luna | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.1-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.1-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.1-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.1-terra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.1-terra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.1-terra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.2-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.2-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.2-astra | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.2-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.2-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.2-sol | 5 | 0 | planned | planned | planned | planned | planned | planned | planned | planned |

USD per pass divides the cost of all attempted requests in the row by the number of passes. A missing measurement makes its aggregate unknown. Zero passes also make USD per pass unknown. Total tokens sum uncached input, cached input and output.

## Savings per accepted task

Each cell subtracts C-present USD per pass from its comparator at the same starting model. Positive values indicate savings. Each comparison includes routing misses, failed answers and unverified answers. The workloads must cover the same cases and repetitions.

| Group | Requested parent | USD saved vs C-absent | USD saved vs ordinary (A or B) |
| --- | --- | --- | --- |
| control | gpt-6-luna | pending | pending |
| control | gpt-6.2-astra | pending | pending |
| redis | gpt-6-astra | pending | pending |
| redis | gpt-6-luna | pending | pending |
| redis | gpt-6-sol | pending | pending |
| redis | gpt-6.1-sol | pending | pending |
| redis | gpt-6.1-terra | pending | pending |
| redis | gpt-6.2-astra | pending | pending |
| redis | gpt-6.2-sol | pending | pending |

## Cache and context by starting configuration

A hit means at least one cached input token anywhere in the request. Hit frequency uses attempts with known hit status. The cached input share divides total cached tokens by all input tokens. Peak input is the largest input token count for one model response across the parent and children. Fixed-traffic uncached USD reprices the observed token traffic at full input rates. Real executions with caching disabled can produce different traffic and latency.

| Phase | Group | Arm | Requested parent | Hits / known | Unknown hit status | Cached input share | Peak input tokens | Fixed-traffic uncached USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calibration | redis | direct | gpt-6-astra | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6-luna | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6-sol | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.1-sol | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.1-terra | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.2-astra | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.2-sol | planned | planned | planned | planned | planned |
| evaluation | control | B | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | control | C-absent | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | control | C-present | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | control | A | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | control | C-absent | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | control | C-present | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6-astra | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-astra | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-astra | planned | planned | planned | planned | planned |
| evaluation | redis | B | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-luna | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6-sol | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.1-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.1-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.1-sol | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.1-terra | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.1-terra | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.1-terra | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.2-astra | planned | planned | planned | planned | planned |
| evaluation | redis | A | gpt-6.2-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-absent | gpt-6.2-sol | planned | planned | planned | planned | planned |
| evaluation | redis | C-present | gpt-6.2-sol | planned | planned | planned | planned | planned |

## Experimental spend by phase

These totals count physical requests across the experiment. The arm rows above give the cost of serving a request under each policy.

| Phase | Planned | Attempted | Total USD | Fixed-traffic uncached USD |
| --- | --- | --- | --- | --- |
| calibration | 35 | 0 | planned | planned |
| evaluation | 111 | 0 | planned | planned |
| All phases | 146 | 0 | planned | planned |
