#zad1
# HELP log_attempts_total Liczba prób sprawdzenia hasła zarejestrowanych przez usługę log
# TYPE log_attempts_total counter
log_attempts_total{found="true"} 2.0
log_attempts_total{found="false"} 21.0

#zad2
https://github.com/Michuu0/Breach-checker/actions/runs/47327753968


Usługa log zapisała próbę 0s
Run docker compose logs log | grep "'hash_prefix': '7c4a8'"
time="2026-12-04T11:44:59Z" level=warning msg="The \"GRAFANA_PASSWORD\" variable is not set. Defaulting to a blank string."
log-1  | log: {'time': '2026-12-04T11:44:59+00:00', 'hash_prefix': '7c4a8', 'found': True}