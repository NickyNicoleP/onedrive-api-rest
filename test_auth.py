import msal

CLIENT_ID = "2c9a273b-82ef-4e8e-8b7c-f38130bddd5c"
CLIENT_SECRET = "d542a156-ce37-4883-b802-adcc6e28c17f"
TENANT_ID = "consumers"

app = msal.PublicClientApplication(
    CLIENT_ID,
    authority=f"https://login.microsoftonline.com/{TENANT_ID}"
)

result = app.acquire_token_interactive(scopes=["Files.ReadWrite.All", "User.Read"])
print("Token obtenido:")
print("access_token" in result)
if "error" in result:
    print("Error:", result.get("error_description"))
