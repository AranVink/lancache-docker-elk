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
docker compose -f docker-compose.yml -f extenstions/filebeat/filebeat-compose.yml up -d
```

## Cleanup

```bash
# Tear down containers
docker compose -f docker-compose.yml -f extensions/filebeat/filebeat-compose.yml down
# !Optional!: Remove any unused volumes (including elastic)
docker volume prune
```
