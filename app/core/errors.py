from fastapi import HTTPException, status


class AppError:
    """Centralised HTTP error responses with machine-readable codes."""

    @staticmethod
    def not_found(detail: str, code: str = "NOT_FOUND") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": code, "message": detail},
        )

    @staticmethod
    def conflict(detail: str, code: str = "CONFLICT") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": code, "message": detail},
        )

    @staticmethod
    def unauthorized(detail: str = "Invalid credentials") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": detail},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @staticmethod
    def forbidden(detail: str = "Not enough permissions") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": detail},
        )

    @staticmethod
    def unprocessable(detail: str, code: str = "VALIDATION_ERROR") -> HTTPException:
        return HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": code, "message": detail},
        )
