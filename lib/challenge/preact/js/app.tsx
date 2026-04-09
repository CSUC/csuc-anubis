import { render, h, Fragment } from "preact";
import { useState, useEffect } from "preact/hooks";
import { g, j, r, u, x } from "./xeact.js";
import { Sha256 } from "@aws-crypto/sha256-js";

/** @jsx h */
/** @jsxFrag Fragment */

function toHexString(arr: Uint8Array) {
  return Array.from(arr)
    .map((c) => c.toString(16).padStart(2, "0"))
    .join("");
}

interface PreactInfo {
  redir: string;
  challenge: string;
  difficulty: number;
  connection_security_message: string;
  loading_message: string;
}

const App = () => {
  const [state, setState] = useState<PreactInfo>();
  const [passed, setPassed] = useState<boolean>(false);
  const [challenge, setChallenge] = useState<string | null>(null);

  useEffect(() => {
    setState(j("preact_info"));
  }, []);

  useEffect(() => {
    if (state === undefined) {
      return;
    }

    const hash = new Sha256("");
    hash.update(state.challenge);
    setChallenge(toHexString(hash.digestSync()));
  }, [state]);

  useEffect(() => {
    if (state === undefined) {
      return;
    }

    const timer = setTimeout(() => {
      setPassed(true);
    }, state?.difficulty * 125);

    return () => clearTimeout(timer);
  }, [challenge]);

  useEffect(() => {
    if (state === undefined) {
      return;
    }

    if (challenge === null) {
      return;
    }

    const redir = state.redir;
    if (typeof redir !== "string" || redir.length === 0) {
      return;
    }

    window.location.href = u(redir, {
      result: challenge,
    });
  }, [passed]);

  return (
    <>
      {state !== undefined && (
        <>
          <p id="status">{state.loading_message}</p>
          <p>{state.connection_security_message}</p>
        </>
      )}
    </>
  );
};

x(g("app"));
render(<App />, g("app"));
