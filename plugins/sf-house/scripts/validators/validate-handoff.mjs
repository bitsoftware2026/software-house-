#!/usr/bin/env node
/**
 * Validador determinístico de contratos de documentação ACID da Software House.
 * Uso:
 *   node knowledge/documents/validate-handoff.mjs <arquivo.md> [--strict-handoff]
 *   node knowledge/documents/validate-handoff.mjs --check-templates
 */
import fs from "node:fs";
import path from "node:path";

const REQUIRED_DOCS = [
  "PITCH",
  "DOMINIO",
  "PRD",
  "GROWTH",
  "EPICO",
  "BACKLOG",
  "ACCEPTANCE-CRITERIA",
  "ADR",
  "SDD",
  "TASK-PR",
  "RUNBOOK",
  "QUALITY-REPORT",
];

const REQUIRED_FRONTMATTER = [
  "doc_type",
  "phase",
  "owner_agent",
  "handoff_to",
  "acid_status",
];

function parseFrontmatter(content) {
  const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return null;
  const fm = {};
  for (const line of match[1].split(/\r?\n/)) {
    const idx = line.indexOf(":");
    if (idx === -1) continue;
    const key = line.slice(0, idx).trim();
    const val = line.slice(idx + 1).trim().replace(/^["']|["']$/g, "");
    if (key) fm[key] = val;
  }
  return fm;
}

function validateFile(filePath, strictHandoff = false) {
  const errors = [];
  if (!fs.existsSync(filePath)) {
    return [`Arquivo não encontrado: ${filePath}`];
  }
  const content = fs.readFileSync(filePath, "utf8");
  const fm = parseFrontmatter(content);

  if (!fm) {
    errors.push("Frontmatter YAML obrigatório ausente no topo do documento (--- ... ---).");
  } else {
    for (const key of REQUIRED_FRONTMATTER) {
      if (!fm[key]) errors.push(`Campo obrigatório ausente no frontmatter: '${key}'.`);
    }
    if (strictHandoff && fm.acid_status !== "READY_FOR_HANDOFF") {
      errors.push(`acid_status deve ser 'READY_FOR_HANDOFF' para promover/passar bastão (atual: '${fm.acid_status || ""}').`);
    }
  }

  if (!content.includes("[EXIT GATE ACID]")) {
    errors.push("Seção obrigatória '[EXIT GATE ACID]' ausente.");
  }

  if (strictHandoff) {
    const gateSection = content.split("[EXIT GATE ACID]")[1] || "";
    const unchecked = gateSection.match(/- \[ \]/g);
    if (unchecked && unchecked.length > 0) {
      errors.push(`Existem ${unchecked.length} item(ns) não marcados '- [ ]' no [EXIT GATE ACID].`);
    }
  }

  return errors;
}

const args = process.argv.slice(2);
if (args.includes("--check-templates")) {
  let failed = 0;
  for (const dir of REQUIRED_DOCS) {
    const tpl = path.join("knowledge/documents", dir, "TEMPLATE.md");
    const errs = validateFile(tpl, false);
    if (errs.length > 0) {
      console.error(`FAIL ${tpl}:`, errs.join(" | "));
      failed++;
    } else {
      console.log(`OK   ${tpl}`);
    }
  }
  if (failed > 0) process.exit(1);
  console.log(`\nSucesso: ${REQUIRED_DOCS.length}/${REQUIRED_DOCS.length} templates ACID válidos.`);
} else if (args.length > 0) {
  const target = args[0];
  const strict = args.includes("--strict-handoff");
  const errs = validateFile(target, strict);
  if (errs.length > 0) {
    console.error(`REPROVADO (${target}):\n- ${errs.join("\n- ")}`);
    process.exit(1);
  }
  console.log(`APROVADO (${target})${strict ? " [STRICT HANDOFF OK]" : ""}`);
} else {
  console.log("Uso: node knowledge/documents/validate-handoff.mjs <arquivo.md> [--strict-handoff] | --check-templates");
}

