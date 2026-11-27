export type PluginNavSection = "primary" | "operations";

export type FeaturePluginUiKind =
  | "builtin_view"
  | "table_crud"
  | "custom_html"
  | "right_pane";

export interface FeaturePluginNavSlot {
  section: PluginNavSection;
  label: string;
  iconName: string;
  order: number;
}

export interface FeaturePluginTableColumn {
  key: string;
  label: string;
  type: "text" | "number" | "select" | "secret";
  options?: string[];
  placeholder?: string;
  required?: boolean;
}

export interface FeaturePluginManifest {
  format: "teletele-feature-v1";
  id: string;
  name: string;
  version: string;
  category: string;
  iconEmoji: string;
  accentColor: string;
  description: string;
  uiKind: FeaturePluginUiKind;
  navSlot?: FeaturePluginNavSlot | null;
  rightPaneSlot?: string | null;
  contributedTools: string[];
  contributedRoutes: string[];
  contributedHooks: string[];
  tableColumns?: FeaturePluginTableColumn[];
  statusColumnKey?: string;
  customHtml?: string;
  agentPromptGuide?: string;
}

export interface BusinessPluginOutboundRule {
  id: string;
  name: string;
  pattern: string;
  flags?: string;
  severity: "P0" | "P1" | "P2";
  rewriteHint?: string;
}

export interface BusinessPluginInboundRule {
  id: string;
  name: string;
  pattern: string;
  flags?: string;
  chatTypes?: Array<"private" | "group" | "channel">;
  action: "drop" | "drop_and_blacklist" | "tag_contact" | "priority_hint";
  tags?: string[];
  hint?: string;
  enabled: boolean;
}

export interface BusinessPluginToolDef {
  name: string;
  description: string;
  runtime: "python3" | "node" | "sh";
  parameters: Record<string, unknown>;
  scriptCode: string;
  cardTitle?: string;
}

export interface BusinessPluginManifest {
  format: "teletele-plugin-v1";
  id: string;
  name: string;
  version: string;
  category: string;
  author: string;
  description: string;
  iconEmoji: string;
  accentColor: string;
  requiredVaultKeys: string[];
  starterPrompts: string[];
  inboundRules?: BusinessPluginInboundRule[];
  tools?: BusinessPluginToolDef[];
}

export type FeaturePluginInput = Omit<
  FeaturePluginManifest,
  | "format"
  | "version"
  | "category"
  | "iconEmoji"
  | "accentColor"
  | "description"
  | "contributedTools"
  | "contributedRoutes"
  | "contributedHooks"
> &
  Partial<
    Pick<
      FeaturePluginManifest,
      | "version"
      | "category"
      | "iconEmoji"
      | "accentColor"
      | "description"
      | "contributedTools"
      | "contributedRoutes"
      | "contributedHooks"
    >
  >;

export function defineFeaturePlugin(
  input: FeaturePluginInput
): FeaturePluginManifest {
  const cleanId = input.id.trim().toLowerCase();
  const defaultTools =
    input.uiKind === "table_crud"
      ? [
          `feature_${cleanId}_list_records`,
          `feature_${cleanId}_upsert_record`,
          `feature_${cleanId}_delete_record`,
        ]
      : [];
  const defaultRoutes =
    input.uiKind === "table_crud"
      ? [
          `GET /api/feature-plugins/${cleanId}/records`,
          `POST /api/feature-plugins/${cleanId}/records`,
          `DELETE /api/feature-plugins/${cleanId}/records/:id`,
        ]
      : [];

  return {
    format: "teletele-feature-v1",
    version: "1.0.0",
    category: "Custom Feature",
    iconEmoji: input.uiKind === "custom_html" ? "🖥️" : "🗄️",
    accentColor: "#74b9ff",
    description: "",
    contributedTools: defaultTools,
    contributedRoutes: defaultRoutes,
    contributedHooks: [],
    ...input,
    id: cleanId,
  };
}

export function validateFeaturePluginManifest(
  manifest: Partial<FeaturePluginManifest>
): { valid: boolean; errors: string[] } {
  const errors: string[] = [];
  if (!manifest.id || !/^[a-z0-9][a-z0-9_-]{1,48}$/.test(manifest.id)) {
    errors.push("id must match ^[a-z0-9][a-z0-9_-]{1,48}$");
  }
  if (!manifest.name || !String(manifest.name).trim()) {
    errors.push("name is required");
  }
  if (
    manifest.uiKind === "table_crud" &&
    (!Array.isArray(manifest.tableColumns) || manifest.tableColumns.length === 0)
  ) {
    errors.push("table_crud feature plugins require at least one table column");
  }
  if (
    manifest.uiKind === "custom_html" &&
    (!manifest.customHtml || !manifest.customHtml.trim())
  ) {
    errors.push("custom_html feature plugins require customHtml");
  }
  return { valid: errors.length === 0, errors };
}
