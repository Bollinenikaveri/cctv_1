import { createContext, useContext, useState, useEffect, type ReactNode } from "react";
import { login as apiLogin, signup as apiSignup, getCurrentUser, googleLogin as apiGoogleLogin } from "../services/api";

interface User {
    id: string;
    name: string;
    email: string;
    role: string;
    created_at: string;
    last_login?: string;
}

interface AuthContextType {
    user: User | null;
    loading: boolean;
    login: (email: string, password: string) => Promise<void>;
    signup: (name: string, email: string, password: string) => Promise<void>;
    loginWithGoogle: (token: string) => Promise<void>;
    logout: () => void;
    isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);

    // Check for existing session on mount
    useEffect(() => {
        const checkAuth = async () => {
            const token = localStorage.getItem("auth_token");
            if (token) {
                try {
                    const userData = await getCurrentUser();
                    setUser(userData);
                } catch (error) {
                    // Token is invalid, clear it
                    localStorage.removeItem("auth_token");
                }
            }
            setLoading(false);
        };

        checkAuth();
    }, []);

    const login = async (email: string, password: string) => {
        const response = await apiLogin(email, password);
        localStorage.setItem("auth_token", response.access_token);
        setUser(response.user);
    };

    const signup = async (name: string, email: string, password: string) => {
        const response = await apiSignup(name, email, password);
        localStorage.setItem("auth_token", response.access_token);
        setUser(response.user);
    };

    const loginWithGoogle = async (token: string) => {
        const response = await apiGoogleLogin(token);
        localStorage.setItem("auth_token", response.access_token);
        setUser(response.user);
    };

    const logout = () => {
        localStorage.removeItem("auth_token");
        setUser(null);
    };

    const value = {
        user,
        loading,
        login,
        signup,
        loginWithGoogle,
        logout,
        isAuthenticated: !!user,
    };

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
}
