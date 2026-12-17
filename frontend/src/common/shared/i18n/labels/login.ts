import { defineLabels } from "./defineLabels";

export const loginLabels = defineLabels({
  "login.googleNoCredential": "Google did not return a sign-in credential.",
  "login.googleFailed": "Google sign-in failed. Please try again.",
  "login.orgSsoNotConfigured":
    "Organization SSO is not configured yet. Contact your administrator to connect your identity provider.",
  "login.microsoftFailed": "Microsoft sign-in failed. Please try again.",
  "login.googleCancelled":
    "Google sign-in was cancelled or could not start. Check the Google client ID and authorized JavaScript origins.",
  "login.microsoftNotConfigured": "Microsoft sign-in is not configured.",
  "login.microsoftNoIdToken": "Microsoft did not return an ID token.",
  "login.welcomeTitle": "Welcome Back to TaskFlow",
  "login.continueOrgSso": "Continue with organization SSO",
  "login.welcomeSubtitle": "Sign in to your personal or organization workspace.",
  "login.emailAddress": "Email Address",
  "login.password": "Password",
  "login.comingSoon": "Coming soon",
  "login.forgotPassword": "Forgot Password?",
  "login.signingIn": "Signing in...",
  "login.signIn": "Sign In",
  "login.orContinueWith": "OR CONTINUE WITH GOOGLE OR MICROSOFT",
  "login.microsoftEnableHint": "Set VITE_MICROSOFT_CLIENT_ID to enable Microsoft sign-in",
  "login.continueMicrosoft": "Continue with Microsoft",
  "login.termsNotice": "Terms of Service · Privacy Policy · Need an account? ",
  "login.register": "Register",
  "login.errorEnterBoth": "Please enter both email and password.",
  "login.errorFailed": "Login failed.",
  "login.signedInToast": "Signed in successfully.",
});
