from database.connection import get_connection


class ToolRepository:
    @staticmethod
    def get_all() -> list[dict]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    serial_number,
                    name,
                    description,
                    status,
                    is_loaned,
                    next_calibration_date
                FROM tools
                ORDER BY name, serial_number
                """
            ).fetchall()

        return [dict(row) for row in rows]

    @staticmethod
    def create(
        serial_number: str,
        name: str,
        description: str,
        status: str,
        next_calibration_date: str | None,
    ) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO tools (
                    serial_number,
                    name,
                    description,
                    status,
                    next_calibration_date
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    serial_number,
                    name,
                    description,
                    status,
                    next_calibration_date,
                ),
            )

            connection.commit()

    @staticmethod
    def update(
        tool_id: int,
        serial_number: str,
        name: str,
        description: str,
        status: str,
        next_calibration_date: str | None,
    ) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE tools
                SET
                    serial_number = ?,
                    name = ?,
                    description = ?,
                    status = ?,
                    next_calibration_date = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    serial_number,
                    name,
                    description,
                    status,
                    next_calibration_date,
                    tool_id,
                ),
            )

            connection.commit()

    @staticmethod
    def update_status(
        tool_id: int,
        status: str,
    ) -> None:
        valid_statuses = {
            "Disponible",
            "Mantenimiento",
            "Calibracion",
            "Danada",
        }

        if status not in valid_statuses:
            raise ValueError("El estado seleccionado no es válido.")

        with get_connection() as connection:
            result = connection.execute(
                """
                UPDATE tools
                SET
                    status = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                  AND is_loaned = 0
                """,
                (
                    status,
                    tool_id,
                ),
            )

            if result.rowcount == 0:
                raise ValueError(
                    "No se encontró la herramienta o está prestada."
                )

            connection.commit()
