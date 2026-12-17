import { AuthCredit } from "./Auth.styles";
import { useTranslation } from "../../shared/i18n/hooks/useTranslation";

export function AuthFooter({ inFlow = false }: { inFlow?: boolean }) {
  const { t } = useTranslation();
  return (
    <AuthCredit $inFlow={inFlow} data-testid="auth-company-footer">
      {t("auth.companyFooter", { year: new Date().getFullYear() })}
    </AuthCredit>
  );
}
