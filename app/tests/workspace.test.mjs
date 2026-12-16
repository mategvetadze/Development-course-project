import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import ts from "typescript";
import platformModule from "../lib/platform.ts";
import copyModule from "../lib/ui-copy.ts";
import translationModule from "../lib/translations.ts";
const {formatDate}=platformModule;
const {ENGLISH_UI,uiCopy}=copyModule;
const {interfaceError,translateServiceText,validLocale}=translationModule;

test("Georgian is the default and account errors translate in both directions",()=>{
  assert.equal(validLocale(undefined),"ka");assert.equal(validLocale("xx"),"ka");assert.equal(validLocale("en"),"en");
  const original="პროფილი სხვა ფანჯარაში შეიცვალა. განაახლეთ გვერდი";
  const english=translateServiceText(original,"en");
  assert.match(english,/another window/);assert.equal(translateServiceText(english,"ka"),original);
  assert.match(interfaceError(new TypeError("Failed to fetch"),"en"),/connection/);
});

test("dates remain Georgian even in a browser without Georgian ICU data",()=>{
  const original=Intl.DateTimeFormat.supportedLocalesOf;
  try{
    Intl.DateTimeFormat.supportedLocalesOf=()=>[];
    assert.equal(formatDate("2026-12-15T22:30:00Z","ka"),"16 დეკ. 2026");
    assert.equal(formatDate(null,"en"),"Not stated");
    assert.equal(formatDate("invalid","ka"),"უცნობია");
  }finally{Intl.DateTimeFormat.supportedLocalesOf=original;}
});

test("every preserved curator and privacy copy lookup has a reviewed English value",()=>{
  let checked=0;
  for(const path of ["components/AdminWorkspace.tsx","components/CuratorForm.tsx","app/privacy/page.tsx"]){
    const source=fs.readFileSync(path,"utf8"),ast=ts.createSourceFile(path,source,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);
    function visit(node){
      if(ts.isCallExpression(node)&&node.expression.getText(ast)==="copy"&&ts.isStringLiteral(node.arguments[0])){
        const key=node.arguments[0].text;
        assert.ok(ENGLISH_UI[key],path+": missing English copy for "+key);
        assert.doesNotMatch(uiCopy(key,"en"),/[\u10a0-\u10ff]/);checked++;
      }
      ts.forEachChild(node,visit);
    }visit(ast);
  }
  assert.ok(checked>100);
});
