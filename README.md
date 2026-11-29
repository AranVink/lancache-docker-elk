# LANCache Dashboard with Docker ELK

This repository contains a LANCache dashboard on the ELK stack, which is based on [logstash from lancachenet](https://github.com/lancachenet/logstash), but uses [docker-elk](https://github.com/deviantony/docker-elk) as a stable and more maintained base for the ELK stack.

I created this fork since the original LANCache one included support up until ELK stack 7.x. Migrating the existing code with all the major changes to ELK itself (security, changes to intial setup requirements) proved to be a hassle.

## Things to note

This is based on docker-elk, which itself claims to not be a blueprint for a production-ready setup. Use at your own risk and be sure to read the [docker-elk documentation](https://github.com/deviantony/docker-elk?tab=readme-ov-file#philosophy), as well as the [official Elastic docs on important system configuration](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/important-system-configuration)

## How to get started

Update the .env file with your own passwords, don't forget to update the filebeat and beats password as indicated with `changeme`, these are required for this setup to work.


```bash
# Build images
docker compose -f docker-compose.yml -f extensions/filebeat/filebeat-compose.yml build

# Run setup to create keys and roles
docker compose -f docker-compose.yml -f extensions/filebeat/filebeat-compose.yml up setup

# Run ELK stack, this includes creating the LANCache dashboards
docker compose -f docker-compose.yml -f extensions/filebeat/filebeat-compose.yml up -d
```

The setup command also downloads `pics_depot_mappings.json` from the latest
[lancache-pics GitHub release](https://github.com/regix1/lancache-pics/releases/latest) before creating users and
roles. To refresh the file without running ELK setup, run:

```bash
python3 setup/download_pics_mappings.py lancache-pics/pics_depot_mappings.json
```

The updater finds the latest release asset by name, validates that it contains a `depotMappings` object, and replaces the
local file atomically. It does not pin a release tag, so it avoids using a version-specific download URL.

The `pics-depot-lookup` service converts `lancache-pics/pics_depot_mappings.json` into a compact Logstash lookup and
checks the source file for updates every five minutes. Logstash reloads the generated lookup every minute. Steam access
events are enriched with `steam_depot_name` and `steam_depot_label`; the Steam depot tables display the app name and
depot ID together. Existing events are not rewritten, so the labels apply as new events are ingested.

## Cleanup

```bash
# Tear down containers
docker compose -f docker-compose.yml -f extensions/filebeat/filebeat-compose.yml down
# !Optional!: Remove any unused volumes (including elastic)
docker volume prune
```
