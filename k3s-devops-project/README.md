# k3s DevOps project

Учебный проект: Task Manager API на FastAPI, PostgreSQL через CloudNativePG, резервное копирование в S3-совместимое хранилище MinIO и развёртывание приложения через Helm.

## Архитектура

- k3s single-node Kubernetes.
- FastAPI Task Manager API — 3 реплики, Service типа NodePort (порт 30080).
- CloudNativePG — PostgreSQL 16, 2 экземпляра (primary + standby).
- MinIO — S3-compatible хранилище для base backups и WAL archive.
- CloudNativePG ScheduledBackup — расписание каждые 5 минут.
- Helm chart — приложение в namespace app.

## Требования к VM

Рекомендуется Ubuntu Server, 4 vCPU, 8 GB RAM (лучше 12 GB), диск 40 GB.

## Установка

1. Скопируйте папку проекта на Ubuntu VM.
2. Установите k3s и Helm:

```bash
cd k3s-devops-project
make install
```

3. Разверните компоненты:

```bash
make deploy
```

Скрипт собирает образ API, импортирует его в containerd k3s, устанавливает CloudNativePG, разворачивает MinIO, создаёт bucket, разворачивает PostgreSQL и приложение через Helm.

## Проверка

```bash
make verify
kubectl get pods -A
kubectl get cluster -n database
kubectl get scheduledbackup,backup -n database
helm list -A
```

API доступно по адресу `http://<VM-IP>:30080`. Документация API: `/docs`, health endpoint: `/health`.

## Примеры API

```bash
curl http://<VM-IP>:30080/health
curl -X POST http://<VM-IP>:30080/tasks -H 'Content-Type: application/json' -d '{"title":"First task","description":"Demo"}'
curl http://<VM-IP>:30080/tasks
```

Создать ручной backup:

```bash
make backup
kubectl get backup -n database
```

## Важные замечания

- В YAML используются демонстрационные пароли. Замените их перед публикацией/production-использованием.
- MinIO с одним экземпляром и локальным PVC предназначен для лабораторной демонстрации, а не для отказоустойчивого production-хранилища.
- Перед production-использованием закрепите версии образов вместо mutable тегов `latest`.
- Конфигурация использует встроенный Barman object store backup API CloudNativePG; при обновлении оператора проверьте актуальные рекомендации CNPG по backup plugin.
- Проверка удаления pod демонстрирует пересоздание pod, но не является полноценным тестом disaster recovery из backup.
