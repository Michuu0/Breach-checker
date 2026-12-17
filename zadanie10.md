# Zadanie 10 — Kubernetes

## 1. Utwardzenie backendu i usługi log

Po pierwszym kubectl apply -f k8s/backend.yaml nowe Pody wpadały w CrashLoopBackOff, a stare nadal działały:

    NAME                       READY   STATUS             RESTARTS   AGE
    backend-69db88c886-ctqw6   1/1     Running            0          42m
    backend-69db88c886-q4d9s   1/1     Running            0          42m
    backend-fd448cb59-8jtdh    0/1     CrashLoopBackOff   4          2m

Fragment logs --previous:

    FileNotFoundError: [Errno 2] No usable temporary directory found in ['/tmp', '/var/tmp', '/usr/tmp', '/app']

Po dodaniu emptyDir dla /tmp:

    uid=999(appuser) gid=999(appuser) groups=999(appuser)
    touch: cannot touch '/etc/test': Read-only file system
    command terminated with exit code 1
    CapEff: 0000000000000000

touch /tmp/test zakończyło się powodzeniem. touch /app/test dla log także, ponieważ log nie było jeszcze wtedy utwardzone. read_only: true z Compose odpowiada readOnlyRootFilesystem: true, security_opt: no-new-privileges:true odpowiada allowPrivilegeEscalation: false, a cap_drop: ALL odpowiada capabilities.drop: ["ALL"]; tmpfs: /tmp realizuje emptyDir z medium: Memory. Strona działała, bo Deployment przy zmianie wzoru Poda tworzy nowe Pody, ale do czasu ich gotowości pozostawia stare; Service kieruje ruch do gotowych endpointów. CapEff: 0000000000000000 oznacza brak aktywnych capabilities jądra.

## 2. Dane w emptyDir i cache

Sprawdzany skrót: bc45408273d7e1914b741c3407b0b559764f7876.

Pierwsze sprawdzenie: {"found": false}

Wyniki operacji:

    INSERT 0 1
    (integer) 0
    {"found": true}
    pod/db-99dccd974-b2jmf condition met
    {"found": true}
     count
    -------
         89
    (1 row)
    (integer) 0
    {"found": true}

Logi backendu:

    [pod/backend-69db88c886-ctqw6/backend] check: hash=bc454... cache=miss
    [pod/backend-69db88c886-ctqw6/backend] check: hash=bc454... cache=hit

Po usunięciu Poda backend nadal odpowiadał true, bo wynik był w Redisie i został zwrócony z cache (cache=hit), bez odczytu PostgreSQL. pgdata jest tu emptyDir, więc po usunięciu Poda dane zniknęły, a nowy kontener uruchomił init.sql ponownie. W Compose pgdata jest trwałym wolumenem nazwanym, więc zwykłe docker compose down i up zachowują dane i nie uruchamiają ponownie init.sql; stałoby się to dopiero po usunięciu wolumenu.

## 3. Skalowanie i awaria usługi log

Po scale backend --replicas 3:

    backend-69db88c886-ctqw6   1/1 Running
    backend-69db88c886-g7nh2   1/1 Running
    backend-69db88c886-q4d9s   1/1 Running

nslookup backend:

    Name:    backend.default.svc.cluster.local
    Address: 10.96.193.232
    command terminated with exit code 1

Przykładowe logi z różnych Podów:

    [pod/backend-69db88c886-ctqw6/backend] check: hash=bc454... cache=hit
    [pod/backend-69db88c886-q4d9s/backend] check: hash=bc454... cache=hit
    [pod/backend-69db88c886-g7nh2/backend] check: hash=bc454... cache=hit

Po apply -f k8s/backend.yaml liczba replik wróciła do dwóch:

    backend-69db88c886-ctqw6   1/1 Running
    backend-69db88c886-q4d9s   1/1 Running

Przy trzech replikach nslookup zwraca jeden adres Service, nie trzy adresy Podów. W Compose nazwa usługi także wskazuje logicznie na usługę, ale Kubernetes Service rozdziela ruch przez endpointy. Frontendu nie trzeba restartować, bo korzysta ze stałej nazwy backend, a Service dynamicznie aktualizuje endpointy. apply zmienił liczbę replik, bo spec.replicas: 2 w manifeście jest źródłem prawdy o stanie pożądanym.

Po zatrzymaniu log:

    {"found":false}
     czas: 1.029127s

Backend odpowiedział, bo zapis do log jest pomocniczy i ma timeout. W Kubernetesie nazwa log nadal istnieje w DNS jako Service, tylko nie ma gotowych endpointów, więc próba połączenia kończy się timeoutem. Dlatego opóźnienie wyniosło około 1 sekundy, znacznie mniej niż po docker compose stop log, gdzie oczekiwanie na niedostępną usługę Compose było dłuższe.
