from django.urls import path


from users.apps import UsersConfig
import users.views as views

app_name = UsersConfig.name

# router = DefaultRouter()
# router.register(r"users", UserViewSet)
# router.register(r"login", SmsTokenObtainPairView, basename="login")

urlpatterns = [
    path("auth/request-code/", views.RequestAuthCodeView.as_view(), name="request-code"),
    path("auth/verify-code/", views.VerifyAuthCodeView.as_view(), name="verify-code"),
    path("auth/refresh-token/", views.RefreshTokenView.as_view(), name="refresh-token"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("profile/", views.UserProfileView.as_view(), name="profile"),
    path("profile/<int:pk>/", views.UserProfileDetailView.as_view(), name="profile-detail"),
    path("profiles/", views.UserListView.as_view(), name="profiles"),
    path("activate-invite/", views.ActivateInviteCodeView.as_view(), name="activate-invite"),
    path("", views.home, name="home"),
    path("get-code/", views.get_code, name="get_code"),
    path("enter-code/", views.enter_code, name="enter_code"),
    path("my-account/", views.my_account, name="my_account"),
    path("sign-out/", views.sign_out, name="sign_out"),
]

# urlpatterns += router.urls
