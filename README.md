# healthcare-management-system
Healthcare Management System using Flask, MySQL and Power BI

## Render deployment

Set these environment variables in Render before deploying:

- `SECRET_KEY`: any long random string
- `DB_HOST`: your MySQL host name
- `DB_PORT`: your MySQL port, usually `3306`
- `DB_USER`: your MySQL user
- `DB_PASSWORD`: your MySQL password
- `DB_NAME`: your MySQL database name, for example `healthcare_db`

You can also set a single `DATABASE_URL` instead:

```text
mysql://user:password@host:3306/database_name
```
