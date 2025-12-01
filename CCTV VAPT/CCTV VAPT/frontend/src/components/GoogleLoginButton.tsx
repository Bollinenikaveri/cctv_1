import { GoogleLogin } from "@react-oauth/google";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";
import { useNavigate } from "react-router-dom";

export default function GoogleLoginButton() {
    const { loginWithGoogle } = useAuth();
    const { showToast } = useToast();
    const navigate = useNavigate();

    const handleGoogleSuccess = async (credentialResponse: any) => {
        try {
            if (!credentialResponse.credential) {
                throw new Error("No credential received from Google");
            }

            await loginWithGoogle(credentialResponse.credential);
            showToast("Successfully logged in with Google!", "success");
            navigate("/"); // Redirect to dashboard
        } catch (error: any) {
            console.error("Google login error:", error);

            const userMessage = error.response?.status === 500
                ? "Google login is still being configured. Please try again in a few minutes or use email/password login."
                : error.message || "Google login failed. Please try again.";

            showToast(userMessage, "error");
        }
    };

    const handleGoogleError = () => {
        console.error("Google login button error - origin likely not allowed");
        showToast("Google login failed. Please try again.", "error");
    };

    return (
        <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={handleGoogleError}
            theme="filled_black"
            size="large"
            text="signin_with"
            shape="rectangular"
        />
    );
}
