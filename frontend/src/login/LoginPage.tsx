import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import type { CredentialResponse } from "@react-oauth/google";
import { LoginForm } from "./components/LoginForm";
import { BackendEnvironmentSelect } from "./components/BackendEnvironmentSelect";
import { useLogin } from "./features/auth/hooks/useLogin";
import { isMicrosoftConfigured, signInWithMicrosoft } from "./features/auth/microsoft";
import { googleLogin } from "./api/auth";
import {
  AuthPromoSection,
  AuthFooter,
  AuthPage,
  AuthContent,
  AuthBrand,
} from "../common/sections/auth";
import TaskflowLogo from "../common/components/TaskflowLogo";
import { useTranslation } from "../common/shared/i18n/hooks/useTranslation";
import { useToast } from "../common/features/notifications/useToast";

export default function LoginPage() {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const toast = useToast();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [socialError, setSocialError] = useState("");
  const { error, loading, submit } = useLogin();

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const destination = await submit(email, password);
    if (destination) navigate(destination);
  }

  async function handleGoogle(response: CredentialResponse) {
    try {
      if (!response.credential) throw new Error(t("login.googleNoCredential"));
      const needsProfileCompletion = await googleLogin(response.credential);
      navigate(needsProfileCompletion ? "/profile" : "/dashboard");
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : t("login.googleFailed");
      setSocialError(message);
      toast("error", message);
    }
  }

  async function handleMicrosoft() {
    setSocialError("");
    try {
      const needsProfileCompletion = await signInWithMicrosoft();
      navigate(needsProfileCompletion ? "/profile" : "/dashboard");
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : t("login.microsoftFailed");
      setSocialError(message);
      toast("error", message);
    }
  }

  function handleOrganizationSSO() {
    setSocialError(t("login.orgSsoNotConfigured"));
    toast("info", t("login.orgSsoNotConfigured"));
  }

  return (
    <AuthPage>
      <AuthPromoSection />
      <AuthContent>
        <AuthBrand>
          <TaskflowLogo />
        </AuthBrand>
        <div className="w-full max-w-md">
          <LoginForm
            email={email}
            setEmail={setEmail}
            password={password}
            setPassword={setPassword}
            error={error || socialError}
            loading={loading}
            onSubmit={handleSubmit}
            onGoogle={handleGoogle}
            onGoogleError={() => setSocialError(t("login.googleCancelled"))}
            microsoftConfigured={isMicrosoftConfigured}
            onMicrosoft={handleMicrosoft}
            onOrganizationSSO={handleOrganizationSSO}
          />
        </div>
        <div className="absolute inset-x-6 bottom-4 flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
          <BackendEnvironmentSelect />
          <AuthFooter inFlow />
        </div>
      </AuthContent>
    </AuthPage>
  );
}
