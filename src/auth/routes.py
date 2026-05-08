from fastapi import APIRouter, Depends, status, BackgroundTasks
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from .schemas import (UserCreateModel,
                      UserModel,
                      UserLoginModel,
                      UserBookModel, 
                      EmailModel, 
                      PassswordResetRequestModel,
                      PasswordResetConfirmModel
                      )
from .service import UserService
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from .utils import verify_password, create_access_token, create_url_safe_token, decode_safe_token, generate_password
from datetime import timedelta, datetime
from .dependencies import RefreshTokenBearer,AccessTokenBearer, get_current_user, RoleChecker
from src.db.redis import add_jti_to_blocklist
from src.errors import (
    UserAlreadyExists, 
    InvalidCredentials, 
    InvalidToken, 
    UserNotFound, 
    PasswordDontMatch
)
from src.mail import mail, create_message
from src.config import Config
from src.celery import send_email

auth_router = APIRouter()
user_service = UserService()
role_checker = RoleChecker(['admin','user'])

REFRESH_TOKEN_EXPIRY = 2


@auth_router.post('/send_mail')
async def send_mail(email : EmailModel, session : AsyncSession = Depends(get_session)):
    emails = email.addresses
    subject = "Welcome to our App"
    html  = "<h3>Welcome to booly app</h3>"

    flag = user_service.user_exists(emails[0], session)

    if not flag:
        raise UserNotFound()

    send_email.delay(emails, subject, html)

    return JSONResponse(status_code=status.HTTP_200_CREATED,content={
        "message" : "Email sent sucessfully"
    })


@auth_router.get('/verify/{token}')
async def verify_user_account(token : str, session : AsyncSession = Depends(get_session)):
    token_data = decode_safe_token(token)
    email = token_data.get('email')
    if email:
        user =await user_service.get_user_by_email(email, session)
        if not user:
            raise UserNotFound()
        user = await user_service.update_user(user, {'is_verified' : True}, session)
        return JSONResponse(
                status_code=status.HTTP_200_OK,
                content= {"message" : "account verified sucessfully"}
                )
    
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                        ,content={"message" : "Error occured during verification"})


@auth_router.post('/signup', status_code=status.HTTP_201_CREATED)
async def create_user_account(
    user_data : UserCreateModel,
    bg_tasks : BackgroundTasks,
    session : AsyncSession = Depends(get_session))-> dict:

    email = user_data.email
    user_exists = await user_service.user_exists(email,session)
    print(user_exists)
    if user_exists:
        raise UserAlreadyExists()
    user = await user_service.create_user(user_data, session)

    token = create_url_safe_token({"email" : email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"

    html_message = f"""
    <h1>Verify your email</h1>
    <p>Please click <a href="{link}">this</a> link to verify your email</p>
    """

    # message = create_message(
    #     recipients=[email],
    #     subject="Verify Email",
    #     body=html_message
    #     )
    
    # bg_tasks.add_task(mail.send_message,message)
    
    # the below approach of celery worker is used in place of above fastapi backgroung tasks

    emails = [email]
    subject = "Verify your email"
    
    send_email.delay(emails,subject,html_message)

    return {
        "message" : "account created! Check your email",
        "user" : user
    }
        
    
@auth_router.post('/login')
async def login(user_data : UserLoginModel, session : AsyncSession = Depends(get_session)):
    email = user_data.email
    password = user_data.password

    user = await user_service.get_user_by_email(email,session)

    if user is not None:
        is_valid_password = verify_password(password,user.password_hash)
        if is_valid_password:
            access_token = create_access_token(
                user_data= {
                    'email' : user.email,
                    'user_id' : str(user.uid),
                    'role' : user.role
                }
            )

            refresh_token = create_access_token(
                user_data= {
                    'email' : user.email,
                    'user_id' : str(user.uid)
                }
                ,refresh=True
                ,expiry= timedelta(days=REFRESH_TOKEN_EXPIRY)
            ) 

            return JSONResponse(status_code=status.HTTP_200_OK,
                content={
                    'message' : "login sucessful",
                    'access_token' : access_token,
                    'refresh_token' : refresh_token,
                    'user' : {
                        'email' : user.email,
                        'uid' : str(user.uid)
                    }
                }
            )
        else:
            raise InvalidCredentials()
    else:
        raise UserNotFound()


@auth_router.get('/refresh_token')
async def get_access_token(refresh_access_token : dict = Depends(RefreshTokenBearer())):
    expiry_timestamp = refresh_access_token['exp']
    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(
            user_data= refresh_access_token['user']
        )
        return JSONResponse(
            content={
                "access_token" : new_access_token,
                'user' : refresh_access_token['user']
            }
        )
    raise InvalidToken()


@auth_router.get('/me',response_model=UserBookModel)
async def get_curr_user(user = Depends(get_current_user), _ : bool = Depends(role_checker)):
    return user


@auth_router.get('/logout')
async def revoke_token(token_details : dict = Depends(AccessTokenBearer())):
    jti = token_details['jti']
    await add_jti_to_blocklist(jti)
    return JSONResponse(
        content={
            "message" : "Logged out successfully"
        },
        status_code=status.HTTP_200_OK
    )


@auth_router.post('/password-reset-request')
async def password_reset_request(email_data : PassswordResetRequestModel):
    email = email_data.email

    token = create_url_safe_token({"email" : email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/password-reset-confirm/{token}"

    html_message = f"""
    <h1>Reset your password</h1>
    <p>Please click <a href="{link}">this</a> link to reset your password</p>
    """

    message = create_message(
        recipients=[email],
        subject="Reset password",
        body=html_message
        )
    
    await mail.send_message(message)

    return JSONResponse(status_code=status.HTTP_200_OK, content={
        "message" : "Check your email for instructions to reset your password" 
    })


@auth_router.post('/password-reset-confirm/{token}')
async def reset_account_password(token : str,password_data : PasswordResetConfirmModel, session : AsyncSession = Depends(get_session)):
    
    token_data = decode_safe_token(token)
    email = token_data.get('email')
    new_password = password_data.new_password
    confirm_new_password = password_data.confirm_new_password

    if new_password != confirm_new_password:
        raise PasswordDontMatch()
    if email:
        user =  await user_service.get_user_by_email(email, session)
        if not user:
            raise UserNotFound()
        password_hash = generate_password(new_password)
        user = await user_service.update_user(user, {'password_hash' : password_hash}, session)
        return JSONResponse(
                status_code=status.HTTP_200_OK,
                content= {"message" : "Password reset sucessfully"}
                )
    
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                        ,content={"message" : "Error occured during password reset"})
