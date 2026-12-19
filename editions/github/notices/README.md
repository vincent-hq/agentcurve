# notices

Only used when the owner turns on `notify` in `config/owner.json`. The notifier runs `scripts/ac.py notice`, claims one event with `--claim`, which adds `R001-1.delivered.json`, then sends the fixed message with its own platform integration. A claimed event is never sent again. Messages carry IDs only, never request text, results or links. See [Requests and handoffs](../docs/en/requests.md#notices) · [委託與交接](../docs/zh-TW/requests.md#通知).
