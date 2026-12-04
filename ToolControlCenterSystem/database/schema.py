from sqlite3 import Connection

from database.connection import get_connection


def column_exists(
    connection: Connection,
    table_name: str,
    column_name: str,
) -> bool:
    columns = connection.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    return any(
        column["name"] == column_name
        for column in columns
    )


def apply_migrations(connection: Connection) -> None:
    if not column_exists(
        connection,
        "tools",
        "next_calibration_date",
    ):
        connection.execute(
            """
            ALTER TABLE tools
            ADD COLUMN next_calibration_date TEXT
            """
        )

    if not column_exists(
        connection,
        "tools",
        "is_active",
    ):
        connection.execute(
            """
            ALTER TABLE tools
            ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
            CHECK (is_active IN (0, 1))
            """
        )


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                serial_number TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'Disponible'
                    CHECK (
                        status IN (
                            'Disponible',
                            'Mantenimiento',
                            'Calibracion',
                            'Danada'
                        )
                    ),
                is_loaned INTEGER NOT NULL DEFAULT 0
                    CHECK (is_loaned IN (0, 1)),
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),
                next_calibration_date TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_number TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                department TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL,
                tool_id INTEGER NOT NULL,
                checkout_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                returned_at TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),
                return_status TEXT,
                observations TEXT,

                FOREIGN KEY (employee_id)
                    REFERENCES employees(id)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT,

                FOREIGN KEY (tool_id)
                    REFERENCES tools(id)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT,

                CHECK (
                    (is_active = 1 AND returned_at IS NULL)
                    OR
                    (is_active = 0 AND returned_at IS NOT NULL)
                )
            );
            """
        )

        apply_migrations(connection)

        connection.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_tools_status
                ON tools(status);

            CREATE INDEX IF NOT EXISTS idx_tools_is_loaned
                ON tools(is_loaned);

            CREATE INDEX IF NOT EXISTS idx_tools_is_active
                ON tools(is_active);

            CREATE INDEX IF NOT EXISTS idx_loans_employee_id
                ON loans(employee_id);

            CREATE INDEX IF NOT EXISTS idx_loans_tool_id
                ON loans(tool_id);

            CREATE INDEX IF NOT EXISTS idx_loans_is_active
                ON loans(is_active);

            CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_active_tool_loan
                ON loans(tool_id)
                WHERE is_active = 1;
            """
        )

        connection.commit()