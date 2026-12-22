"use client";

import * as React from "react";
import type { Locale } from "@/i18n/config";

export function LocaleLangSync({ locale }: { locale: Locale }) {
  React.useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);

  return null;
}
