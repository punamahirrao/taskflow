export interface LoginState {
  loading: boolean;
  error: string;
  setError: (message: string) => void;
  submit: (email: string, password: string) => Promise<string | false>;
}
