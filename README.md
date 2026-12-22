# k3s DevOps project

Исходный проект Task Manager API на FastAPI для развёртывания в k3s/Kubernetes.

В комплекте: CloudNativePG (PostgreSQL primary + standby), MinIO для S3-совместимых бэкапов, ScheduledBackup, Helm chart приложения с несколькими репликами и скрипты установки/деплоя.

Полный архив исходников: `k3s-devops-project.zip`.

> Проект подготовлен как учебный пример. Перед production-использованием замените демонстрационные пароли и закрепите версии контейнерных образов.