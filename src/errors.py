from fastapi import FastAPI, status
from typing import Any, Callable
from fastapi.requests import Request
from fastapi.responses import JSONResponse

class BooklyException(Exception):
    """this is the base class for every exception"""
    pass

class InvalidToken(BooklyException):
    """User has provided an invalid or expired token"""
    pass

class RevokedToken(BooklyException):
    """User has provided a token that has been revoked"""
    pass

class AccessTokenRequired(BooklyException):
    """User has provided a refresh token when an access token is required"""
    pass

class RefreshTokenRequired(BooklyException):
    """User has provided an access token when a refresh token is required"""
    pass

class UserAlreadyExists(BooklyException):
    """User has provided a email which already exists"""
    pass

class TagAlreadyExists(BooklyException):
    """The tag already exists"""
    pass

class InvalidCredentials(BooklyException):
    """User has provided invalid credentials"""
    pass

class InsufficientPermission(BooklyException):
    """User does not have the necessay permission to perform an action"""
    pass

class BookNotFound(BooklyException):
    """Book not found"""
    pass

class TagNotFound(BooklyException):
    """Tag not found"""
    pass

class ReviewNotFound(BooklyException):
    """Review not found"""
    pass

class UserNotFound(BooklyException):
    """User not found"""
    pass

class AccountNotVerified(BooklyException):
    """Account is not verified"""
    pass

class PasswordDontMatch(BooklyException):
    """passwords dont match"""
    pass

def create_exception_handler(status_code : int, initial_detail : Any) -> Callable[[Request,Exception],JSONResponse]:
    
    async def exception_handler(request : Request, exc : BooklyException):
        return JSONResponse(content=initial_detail, status_code=status_code)
    
    return exception_handler

def register_all_errors(app : FastAPI):
    
    app.add_exception_handler(InvalidToken
                          ,create_exception_handler(
                              status_code=status.HTTP_401_UNAUTHORIZED
                              ,initial_detail={
                                  "message": "Token is invalid or expired",
                                  "resolution" : "Please get new token",
                                  "error_code" : "invlid_token"
                                  }
                                )
                            )

    app.add_exception_handler(RevokedToken
                          ,create_exception_handler(
                              status_code=status.HTTP_401_UNAUTHORIZED
                              ,initial_detail={
                                  "message": "Token is invalid or has been revoked",
                                  "resolution" : "Please get new token",
                                  "error_code" : "revoked_token"
                                  }
                                )
                            )

    app.add_exception_handler(AccessTokenRequired
                          ,create_exception_handler(
                              status_code=status.HTTP_401_UNAUTHORIZED
                              ,initial_detail={
                                  "message": "please provide a valid access token",
                                  "resolution" : "Please provide access token",
                                  "error_code" : "access_token_required"
                                  }
                                )
                            )

    app.add_exception_handler(RefreshTokenRequired
                          ,create_exception_handler(
                              status_code=status.HTTP_401_UNAUTHORIZED
                              ,initial_detail={
                                  "message": "please provide a valid refresh token",
                                  "resolution" : "Please provide refresh token",
                                  "error_code" : "refresh_token_required"
                                  }
                                )
                            )

    app.add_exception_handler(UserAlreadyExists
                          ,create_exception_handler(
                              status_code=status.HTTP_409_CONFLICT
                              ,initial_detail={
                                  "message": "User with email already exists",                        
                                  "error_code" : "user_exists"
                                  }
                                )
                            )

    app.add_exception_handler(TagAlreadyExists
                          ,create_exception_handler(
                              status_code=status.HTTP_403_FORBIDDEN
                              ,initial_detail={
                                  "message": "Tag already exists",
                                  "error_code" : "tag_exists"
                                  }
                                )
                            )

    app.add_exception_handler(InvalidCredentials
                          ,create_exception_handler(
                              status_code=status.HTTP_400_BAD_REQUEST
                              ,initial_detail={
                                  "message": "Invalid Email Or Password",
                                  "error_code" : "invalid_email_or_password"
                                  }
                                )
                            )

    app.add_exception_handler(InsufficientPermission
                          ,create_exception_handler(
                              status_code=status.HTTP_400_BAD_REQUEST
                              ,initial_detail={
                                  "message": "You do not have enough permissions to perform this action",
                                  "error_code" : "insufficient_permission"
                                  }
                                )
                            )

    app.add_exception_handler(BookNotFound
                          ,create_exception_handler(
                              status_code=status.HTTP_404_NOT_FOUND
                              ,initial_detail={
                                  "message": "Book Not Found",
                                  "error_code" : "book_not_found"
                                  }
                                )
                            )

    app.add_exception_handler(TagNotFound
                          ,create_exception_handler(
                              status_code=status.HTTP_404_NOT_FOUND
                              ,initial_detail={
                                  "message": "Tag Not Found",
                                  "error_code" : "tag_not_found"
                                  }
                                )
                            )

    app.add_exception_handler(ReviewNotFound
                          ,create_exception_handler(
                              status_code=status.HTTP_404_NOT_FOUND
                              ,initial_detail={
                                  "message": "Review Not Found",
                                  "error_code" : "review_not_found"
                                  }
                                )
                            )

    app.add_exception_handler(UserNotFound
                          ,create_exception_handler(
                              status_code=status.HTTP_404_NOT_FOUND
                              ,initial_detail={
                                  "message": "User Not Found",
                                  "error_code" : "user_not_found"
                                  }
                                )
                            )
    
    app.add_exception_handler(AccountNotVerified, 
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_detail={
                                      "message" : "Accoutn not verified",
                                    "error_code" : "account_not_verified",
                                    "resolution" : "check your email for verification details"
                                  }
                              )
                              )
    
    app.add_exception_handler(PasswordDontMatch,
                              create_exception_handler(
                                  status_code=status.HTTP_400_BAD_REQUEST,
                                  initial_detail={
                                      "message" : "Passwords dont match",
                                      "error_code" : "passwords_dont_match"
                                  }
                              )
                              )

    @app.exception_handler(500)
    async def internal_server_error(request, exc):
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        content={
                            "message" : "something went wrong",
                            "error_code" : "server_error"
                        })
