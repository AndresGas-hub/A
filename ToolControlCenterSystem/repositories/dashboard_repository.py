from database.connection import get_connection


class DashboardRepository:
    @staticmethod
    def get_metrics() -> dict[str, int]:
        metrics = {
            "loaned": 0,
            "available": 0,
            "calibration": 0,
            "maintenance": 0,
            "damaged": 0,
        }

        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT
                    SUM(CASE WHEN is_loaned = 1 THEN 1 ELSE 0 END) AS loaned,
                    SUM(
                        CASE
                            WHEN is_loaned = 0
                            AND status = 'Disponible'
                            THEN 1
                            ELSE 0
                        END
                    ) AS available,
                    SUM(
                        CASE
                            WHEN status = 'Calibracion'
                            THEN 1
                            ELSE 0
                        END
                    ) AS calibration,
                    SUM(
                        CASE
                            WHEN status = 'Mantenimiento'
                            THEN 1
                            ELSE 0
                        END
                    ) AS maintenance,
                    SUM(
                        CASE
                            WHEN status = 'Danada'
                            THEN 1
                            ELSE 0
                        END
                    ) AS damaged
                FROM tools
                """
            ).fetchone()

            if row is not None:
                metrics["loaned"] = row["loaned"] or 0
                metrics["available"] = row["available"] or 0
                metrics["calibration"] = row["calibration"] or 0
                metrics["maintenance"] = row["maintenance"] or 0
                metrics["damaged"] = row["damaged"] or 0

        return metrics

    @staticmethod
    def get_recent_loans(limit: int = 5) -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    employees.full_name AS employee_name,
                    tools.name AS tool_name,
                    tools.serial_number,
                    loans.checkout_at,
                    loans.is_active
                FROM loans
                INNER JOIN employees
                    ON employees.id = loans.employee_id
                INNER JOIN tools
                    ON tools.id = loans.tool_id
                ORDER BY loans.checkout_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [dict(row) for row in rows]