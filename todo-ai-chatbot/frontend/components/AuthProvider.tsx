'use client';
import { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';

interface User {
  id: string;
  email: string;
  name?: string;
}

interface Session {
  user: User;
}

interface SessionContextType {
  session: Session | null;
  isPending: boolean;
  setSession: (session: Session | null) => void;
}

const SessionContext = createContext<SessionContextType>({ session: null, isPending: true, setSession: () => {} });

export function useSession() {
  return useContext(SessionContext);
}

// Mock session provider for development
// In production, this should be replaced with actual authentication
export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSessionState] = useState<Session | null>(null);
  const [isPending, setIsPending] = useState(true);

  const setSession = useCallback((newSession: Session | null) => {
    if (newSession) {
      localStorage.setItem('session', JSON.stringify(newSession));
      setSessionState(newSession);
    } else {
      localStorage.removeItem('session');
      setSessionState(null);
    }
  }, []);

  useEffect(() => {
    // Check for existing session
    const savedSession = localStorage.getItem('session');
    if (savedSession) {
      try {
        setSessionState(JSON.parse(savedSession));
      } catch (e) {
        localStorage.removeItem('session');
      }
    }
    setIsPending(false);
  }, []);

  return (
    <SessionContext.Provider value={{ session, isPending, setSession }}>
      {children}
    </SessionContext.Provider>
  );
}

export default function AuthProvider({ children }: { children: ReactNode }) {
  return <SessionProvider>{children}</SessionProvider>;
}