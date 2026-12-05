# Security policy

Only audit domains and networks you own or are authorized to inspect. This tool makes outbound DNS/HTTP requests.

HTTP requests to non-global addresses are disabled by default. `--allow-private` disables this restriction. DNS rebinding remains possible; run on an isolated, unprivileged system with restricted outbound network access if inputs are untrusted.

Do not disclose vulnerabilities in public issues. Use GitHub private vulnerability reporting if enabled or contact the maintainer privately via their GitHub profile.
