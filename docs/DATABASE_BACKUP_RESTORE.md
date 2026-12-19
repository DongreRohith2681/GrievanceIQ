# Database Backup & Restore Guide - CivicFix / GrievanceIQ

## 1. Automated & Manual Backups (`pg_dump`)
To create a complete backup dump of the PostgreSQL database:
```bash
pg_dump -U postgres -d civicfix -F c -b -v -f civicfix_backup_$(date +%Y%m%d_%H%M%S).dump
```

## 2. Restoring the Database (`pg_restore`)
To restore a backup dump into a PostgreSQL database:
```bash
# Create fresh database if necessary
createdb -U postgres civicfix

# Restore dump
pg_restore -U postgres -d civicfix -v civicfix_backup_YYYYMMDD_HHMMSS.dump
```

## 3. Production Best Practices
- Schedule daily automated cron jobs running `pg_dump` and store backups securely off-site (e.g. AWS S3).
- Test restoration procedures periodically in a staging environment.
