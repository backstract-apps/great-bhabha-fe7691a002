"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from textwrap import dedent


# Middleware: Clerk Authentication Middleware
# Slug: clerk_authentication_middleware
async def clerk_authentication_middleware(request: Request) -> Dict[str, Any]:
    """
    Clerk Authentication Middleware
    Generated from middleware ID: mid_1dc0a4d7923d4bc9925597678a305ebb
    """
    try:
        # Initialize Clerk client with direct key
        CLERK_SECRET_KEY = os.getenv("PACKAGE_CLERK_SECRET_KEY")
        clerk_client = Clerk(bearer_auth=CLERK_SECRET_KEY)

        # Construct an httpx.Request from the FastAPI request headers
        httpx_request = httpx.Request(
            method=request.method, url=str(request.url), headers=request.headers
        )

        # Authenticate with Clerk
        request_state = clerk_client.authenticate_request(
            httpx_request, AuthenticateRequestOptions()
        )

        if request_state.is_signed_in:
            # Get session payload
            session_payload = request_state.payload

            # Try to get user ID from session payload
            user_id = session_payload.get("user_id") or session_payload.get("sub")

            if not user_id:
                # If no user ID, return the session payload as-is
                return {
                    "message": "Session validated but no user ID found",
                    "session_data": session_payload,
                }

            # Try to fetch full user details from Clerk
            try:
                user = clerk_client.users.get(user_id=user_id)
                clerk = {
                    "user_id": user.id,
                    "email_addresses": [
                        email.email_address for email in user.email_addresses
                    ],
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "username": user.username,
                    "image_url": user.image_url,
                    "created_at": user.created_at,
                    "updated_at": user.updated_at,
                    "last_sign_in_at": user.last_sign_in_at,
                    "public_metadata": user.public_metadata,
                    "private_metadata": user.private_metadata,
                    "unsafe_metadata": user.unsafe_metadata,
                }
                return {"clerk": clerk}
            except Exception as user_error:
                # If user fetch fails, return session data with error info
                return {
                    "message": f"Session valid but user fetch failed: {user_error}",
                    "user_id": user_id,
                    "session_data": session_payload,
                }
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid authentication credentials: {request_state.reason}",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_d2caee0e2fe44d21abc29a00111c321d
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def clerk_authentication_clerk_authentication_package_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: clerk_authentication_clerk_authentication_package_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute clerk_authentication_middleware
    middleware_result = await clerk_authentication_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
