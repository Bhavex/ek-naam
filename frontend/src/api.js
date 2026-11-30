const REQUEST_TIMEOUT_MS = 45_000;

const ERROR_MESSAGES = {
  400: "The documents couldn't be checked. Please review the photos and try again.",
  413: "These photos are too large to send. Please choose smaller photos and try again.",
  502: "The checking service is temporarily unavailable. Please try again.",
};

let activeCheckController = null;

function createCheckError(message, code) {
  const error = new Error(message);
  error.code = code;
  return error;
}

export function cancelCurrentCheck() {
  activeCheckController?.abort();
}

function isRecord(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function normalizeField(value) {
  if (!isRecord(value)) return null;
  return {
    value: typeof value.value === "string" ? value.value : null,
    reading: ["confident", "check", "typed"].includes(value.reading) ? value.reading : null,
  };
}

function normalizeFix(value) {
  if (!isRecord(value)) return null;
  return {
    change: typeof value.change === "string" ? value.change : null,
    source: typeof value.source === "string" ? value.source : null,
    binding: typeof value.binding === "boolean" ? value.binding : null,
    text: typeof value.text === "string" ? value.text : null,
    texts: isRecord(value.texts) ? value.texts : null,
  };
}

function normalizeDocument(value) {
  if (!isRecord(value)) return null;
  const fields = isRecord(value.fields) ? value.fields : {};
  return {
    type: typeof value.type === "string" ? value.type : null,
    fields: {
      name: normalizeField(fields.name),
      dob: normalizeField(fields.dob),
    },
  };
}

function normalizeComparison(value) {
  if (!isRecord(value)) return null;
  const field = value.field === "name" || value.field === "dob" ? value.field : null;
  const portal = ["match", "will_likely_fail"].includes(value.portal) ? value.portal : null;
  const comparison = {
    document: typeof value.document === "string" ? value.document : null,
    field,
    portal,
    reference: typeof value.reference === "string" ? value.reference : null,
    value: typeof value.value === "string" ? value.value : null,
    reasons: Array.isArray(value.reasons)
      ? value.reasons.filter((reason) => typeof reason === "string")
      : [],
    fix: normalizeFix(value.fix),
  };

  if (field === "name") {
    comparison.person = ["same_person", "unclear", "different_person"].includes(value.person)
      ? value.person
      : null;
  } else if (field === "dob") {
    comparison.dob = ["match", "different", "year_only", "not_printed", "unreadable", "missing"].includes(value.dob)
      ? value.dob
      : null;
  }

  return comparison;
}

export function normalizeResponse(value) {
  if (!isRecord(value)) {
    throw createCheckError(
      "The service returned an unexpected response. Please try again.",
      "UNREADABLE_RESPONSE"
    );
  }

  const explanation = isRecord(value.explanation) ? value.explanation : {};

  return {
    checkId: typeof value.checkId === "string" ? value.checkId : null,
    scheme: typeof value.scheme === "string" ? value.scheme : null,
    reference: typeof value.reference === "string" ? value.reference : null,
    documents: Array.isArray(value.documents)
      ? value.documents.map(normalizeDocument).filter(Boolean)
      : [],
    comparisons: Array.isArray(value.comparisons)
      ? value.comparisons.map(normalizeComparison).filter(Boolean)
      : [],
    explanation: {
      language: value.explanation?.language === "hi" || value.explanation?.language === "en"
        ? explanation.language
        : null,
      text: typeof explanation.text === "string" ? explanation.text : null,
      audio: typeof explanation.audio === "string" ? explanation.audio : null,
    },
    explanations: isRecord(value.explanations) ? value.explanations : null,
    expiresAt: typeof value.expiresAt === "string" ? value.expiresAt : null,
  };
}

async function mockResponse(language, signal) {
  await new Promise((resolve, reject) => {
    const timerId = setTimeout(() => {
      signal.removeEventListener("abort", onAbort);
      resolve();
    }, 1500);
    function onAbort() {
      clearTimeout(timerId);
      reject(createCheckError("This check was cancelled.", "CANCELLED"));
    }
    if (signal.aborted) {
      onAbort();
    } else {
      signal.addEventListener("abort", onAbort, { once: true });
    }
  });
  return normalizeResponse({
    checkId: "mock-check",
    scheme: "pm-usp-csss",
    reference: "aadhaar",
    documents: [
      {
        type: "aadhaar",
        fields: {
          name: { value: "Pooja Kumari", reading: "confident" },
          dob: { value: "2005-03-14", reading: "confident" },
        },
      },
      {
        type: "marksheet",
        fields: {
          name: { value: "Puja Kumari", reading: "confident" },
          dob: { value: "2005-03-14", reading: "typed" },
        },
      },
      {
        type: "passbook",
        fields: {
          name: { value: "P. Kumari", reading: "check" },
        },
      },
    ],
    comparisons: [
      {
        document: "marksheet",
        field: "name",
        portal: "will_likely_fail",
        person: "same_person",
        reasons: ["phonetic_variant"],
        reference: "Pooja Kumari",
        value: "Puja Kumari",
        fix: {
          change: "aadhaar",
          source: "PM-USP CSSS FAQ Q15a",
          binding: true,
        },
      },
      {
        document: "marksheet",
        field: "dob",
        dob: "match",
        portal: "match",
        reference: "2005-03-14",
        value: "2005-03-14",
        reasons: [],
        fix: null,
      },
      {
        document: "marksheet",
        field: "dob",
        dob: "year_only",
        portal: null,
        reference: "2005-03-14",
        value: "2005",
        reasons: [],
        fix: null,
      },
      {
        document: "passbook",
        field: "name",
        portal: "will_likely_fail",
        person: "unclear",
        reasons: ["initial_only"],
        reference: "Pooja Kumari",
        value: "P. Kumari",
        fix: {
          change: "aadhaar",
          source: "Sample suggestion",
          binding: false,
        },
      },
      {
        document: "passbook",
        field: "dob",
        dob: "not_printed",
        portal: null,
        reference: "2005-03-14",
        value: null,
        reasons: [],
        fix: null,
      },
    ],
    explanation: {
      language,
      text: language === "hi" ? "यह एक नमूना जाँच है।" : "This is a sample check.",
    },
    expiresAt: new Date(Date.now() + 60 * 60 * 1000).toISOString(),
  });
}

function errorMessageForStatus(status) {
  return ERROR_MESSAGES[status] || "The service couldn't check these documents. Please try again.";
}

function errorCodeForStatus(status) {
  return [400, 413, 502].includes(status) ? `HTTP_${status}` : "HTTP_ERROR";
}

export async function runCheck({ language, documents }) {
  const useMock = import.meta.env.VITE_USE_MOCK === "true";
  if (!useMock && !import.meta.env.VITE_API_URL) {
    throw createCheckError(
      "The checking service isn't configured. Please try again later.",
      "CONFIGURATION_ERROR"
    );
  }

  const controller = new AbortController();
  activeCheckController = controller;

  if (useMock) {
    try {
      return await mockResponse(language, controller.signal);
    } finally {
      if (activeCheckController === controller) activeCheckController = null;
    }
  }

  let timedOut = false;
  const timeoutId = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, REQUEST_TIMEOUT_MS);

  try {
    let response;
    for (let attempt = 0; !response; attempt += 1) {
      try {
        response = await fetch(import.meta.env.VITE_API_URL, {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ scheme: "pm-usp-csss", language, documents }),
          signal: controller.signal,
        });
      } catch (error) {
        if (timedOut) {
          throw createCheckError("This is taking longer than expected. Please try again.", "TIMEOUT");
        }
        if (controller.signal.aborted || error?.name === "AbortError") {
          throw createCheckError("This check was cancelled.", "CANCELLED");
        }
        if (attempt >= 1) {
          throw createCheckError(
            "Couldn't connect to the checking service. Check your connection and try again.",
            "NETWORK_ERROR"
          );
        }
        await new Promise((resolve) => setTimeout(resolve, 1000));
        if (typeof document !== "undefined" && document.visibilityState === "hidden") {
          await new Promise((resolve) => {
            const onVisible = () => {
              if (document.visibilityState === "visible") {
                document.removeEventListener("visibilitychange", onVisible);
                resolve();
              }
            };
            document.addEventListener("visibilitychange", onVisible);
          });
        }
      }
    }

    if (!response.ok) {
      let errorBody;
      try {
        errorBody = await response.json();
      } catch (error) {
        if (timedOut) {
          throw createCheckError("This is taking longer than expected. Please try again.", "TIMEOUT");
        }
        if (controller.signal.aborted || error?.name === "AbortError") {
          throw createCheckError("This check was cancelled.", "CANCELLED");
        }
      }
      const code = errorCodeForStatus(response.status);
      const checkError = createCheckError(
        typeof errorBody?.message === "string" && errorBody.message.trim()
          ? errorBody.message
          : errorMessageForStatus(response.status),
        code
      );
      checkError.apiError = typeof errorBody?.error === "string" ? errorBody.error : null;
      checkError.document = typeof errorBody?.document === "string" ? errorBody.document : null;
      throw checkError;
    }

    let body;
    try {
      body = await response.json();
    } catch (error) {
      if (timedOut) {
        throw createCheckError("This is taking longer than expected. Please try again.", "TIMEOUT");
      }
      if (controller.signal.aborted || error?.name === "AbortError") {
        throw createCheckError("This check was cancelled.", "CANCELLED");
      }
      throw createCheckError(
        "The checking service returned a response we couldn't read. Please try again.",
        "UNREADABLE_RESPONSE"
      );
    }
    return normalizeResponse(body);
  } finally {
    clearTimeout(timeoutId);
    if (activeCheckController === controller) activeCheckController = null;
  }
}
