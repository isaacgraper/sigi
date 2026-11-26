# SonarQube

A local SonarQube for reading the code's quality and coverage. It runs on a development
machine, not on the VPS, and nothing in CI depends on it.

## Start it

```bash
docker compose -f docker-compose.sonarqube.yml up -d
```

Open <http://localhost:9000> and sign in with `admin` / `admin`; it asks for a new password.
It takes a minute to start. Then create a token: your avatar, **My Account**, **Security**,
**Generate Tokens**, type `User`.

## Coverage reports

Backend, from `backend/`, with the real PostgreSQL the tests need:

```bash
cd backend
poetry run pytest --cov=app --cov-report=xml
cd ..
```

Frontend, from `frontend/`. The coverage plugin is not a dependency of the project, so it is
installed without saving it:

```bash
cd frontend
npm i --no-save --legacy-peer-deps @vitest/coverage-v8@4.1.11
npx vitest run --coverage --coverage.provider=v8 \
  --coverage.include='lib/**' --coverage.include='components/**' --coverage.include='app/**' \
  --coverage.reporter=lcov
sed -i 's#^SF:\([^/]\)#SF:frontend/\1#' coverage/lcov.info
cd ..
```

The `sed` prefixes each path with `frontend/`, so Sonar finds the file from the repository root.

## Scan

From the repository root. The repository is mounted at the same path inside the scanner, because
`coverage.xml` records absolute paths:

```bash
read -rs SONAR_TOKEN
docker run --rm --network host -v "$PWD:$PWD" -w "$PWD" \
  -e SONAR_HOST_URL=http://localhost:9000 -e SONAR_TOKEN="$SONAR_TOKEN" \
  sonarsource/sonar-scanner-cli
```

`read -rs` waits for the token without echoing it: paste it and press Enter. The result is at
<http://localhost:9000/dashboard?id=sigi>.

If a file shows 0% coverage that the tests do run, the report paths did not match the sources:
compare a `filename` in `backend/coverage.xml` or an `SF:` line in `frontend/coverage/lcov.info`
with the path under `sonar.sources` in `sonar-project.properties`.

## Stop it

```bash
docker compose -f docker-compose.sonarqube.yml down
```

This keeps the analysis history in its volumes. Do not add `-v` unless you want it erased.
