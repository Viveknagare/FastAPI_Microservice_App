from fastapi import Request, HTTPException, Depends
import jwt, os
import requests

JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")
USER_SERVICE_URL=os.getenv("USER_SERVICE_URL")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL")

#get_current_user calls the getUserService which calls me api from user service
def getUserService(token:str):
    apiUrl = f"{USER_SERVICE_URL}/me"
    response = requests.get(apiUrl, headers={"authorization" : token})
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="You are unauthorized")
    user = response.json()
    return user

    
    
# to find person associated with the current product based on the token he passes
def get_current_user(request : Request) -> dict:
    token = request.headers.get("authorization", None)
    print(token)
    
    if not token:
        raise HTTPException(status_code=401, detail="You are unauthorized")
    
    token = token.split(" ")[-1]
    
    try:
        jwt.decode(token, key=JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM]) #validates the token
        user = getUserService(token) #calls the getUserService line 14 which calls the me api from users to get the current user by decoding the Token
        return user 
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401,detail="Invalid Token")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401,detail="Token expired")




def get_admin_user(user : dict = Depends(get_current_user)) -> dict:
    if user.get("role", "user") != "admin":
        raise HTTPException(status_code=401, detail="You are unauthorized to access this. Only admin can access")
    return user


def getProductService(productId):   #this is called by create-order api for every product that user sents to create order to check whether the product exists or not
    apiUrl = f"{PRODUCT_SERVICE_URL}/one/{productId}"
    response = requests.get(apiUrl)
    if response.status_code != 200:
        return None
    product = response.json()
    return product

