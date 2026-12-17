import {test,expect,Page} from "@playwright/test";
import {mkdir} from "node:fs/promises";
import {syntheticCV} from "./cv-fixture";

async function register(page:Page){
  await page.goto("/register");await page.getByRole("button",{name:"English",exact:true}).click();
  await page.getByLabel("Email",{exact:true}).fill(`refine-${Date.now()}@example.test`);
  await page.getByLabel("Password",{exact:true}).fill("synthetic-refinement-password");
  await page.getByLabel("Confirm password",{exact:true}).fill("synthetic-refinement-password");
  await page.getByRole("button",{name:"Create account",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Career profile",exact:true})).toBeVisible();
}
const cv={name:"synthetic-cv.docx",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document",buffer:syntheticCV};
async function capture(page:Page,path:string){
  await page.evaluate(async()=>{await document.fonts.ready;window.scrollTo(0,0);document.querySelector('dialog[open]')?.scrollTo(0,0);});
  await page.screenshot({path,fullPage:!(await page.locator('dialog[open]').count())});
}

test("initial CV selection, one save, honest partial failure, retry, replacement and deletion",async({page,context})=>{
  test.setTimeout(120000);
  await register(page);
  await expect(page.getByRole("button",{name:"Choose file",exact:true})).toBeEnabled();
  await page.getByLabel("Study or professional field",{exact:true}).fill("Law");
  await page.getByLabel("Skills",{exact:true}).fill("Excel");await page.getByLabel("Skills",{exact:true}).press("Enter");
  await page.getByLabel("Minimum salary, GEL",{exact:true}).fill("550");
  await page.getByLabel("Add CV",{exact:true}).setInputFiles(cv);
  await expect(page.getByText(/synthetic-cv.docx · Will save with profile/)).toBeVisible();
  const before=await(await context.request.get("/service/api/me")).json();expect(before.onboarding_complete).toBe(false);
  expect((await(await context.request.get("/service/api/me/cv")).json()).status).toBe("absent");
  await page.getByRole("link",{name:"Opportunities",exact:true}).click();
  await expect(page.getByRole("dialog",{name:"You have unsaved changes"})).toBeVisible();
  await page.getByRole("button",{name:"Stay on page",exact:true}).click();
  await page.route("**/service/api/me/cv",async route=>route.request().method()==="POST"?route.fulfill({status:503,json:{detail:"Unavailable"}}):route.continue());
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.locator(".profile-form").getByRole("alert")).toContainText("Profile saved, but the CV could not be saved.");
  await expect(page.getByLabel("Study or professional field",{exact:true})).toHaveValue("Law");
  expect((await(await context.request.get("/service/api/me")).json()).onboarding_complete).toBe(true);
  await page.unroute("**/service/api/me/cv");
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("CV processed and ready",{exact:true})).toBeVisible({timeout:30000});
  await page.getByLabel("Replace CV",{exact:true}).setInputFiles({name:"invalid.pdf",mimeType:"application/pdf",buffer:Buffer.from("%PDF-1.4 invalid synthetic fixture")});
  await page.getByLabel("Your career preferences",{exact:true}).fill("Law internship with flexible hours");
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("CV processing failed",{exact:true})).toBeVisible({timeout:30000});
  await expect(page.locator(".profile-form").getByRole("alert")).toContainText("Profile saved, but the CV could not be saved.");
  expect((await(await context.request.get("/service/api/me")).json()).preferences.career_preferences).toBe("Law internship with flexible hours");
  await page.getByLabel("Replace CV",{exact:true}).setInputFiles(cv);
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("CV processed and ready",{exact:true})).toBeVisible({timeout:30000});
  await expect(page.getByLabel("Personalize matches with AI",{exact:true})).not.toBeChecked();
  await expect(page.getByLabel("Share CV context with Gemini",{exact:true})).not.toBeChecked();
  await page.getByLabel("Share CV context with Gemini",{exact:true}).check();
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("Profile saved. Your next search will use these preferences.",{exact:true})).toBeVisible();
  await page.reload();await expect(page.getByLabel("Share CV context with Gemini",{exact:true})).toBeChecked();
  await expect(page.getByLabel("Personalize matches with AI",{exact:true})).not.toBeChecked();
  await expect(page.getByRole("button",{name:"Remove Excel",exact:true})).toBeVisible();
  await expect(page.getByLabel("Minimum salary, GEL",{exact:true})).toHaveValue("550");
  await page.getByRole("button",{name:"Delete CV",exact:true}).click();
  await page.getByRole("dialog").getByRole("button",{name:"Delete CV",exact:true}).click();
  await expect(page.getByText("No CV added",{exact:true})).toBeVisible();
});

test("compact navigation, persistent vacancy actions, notification disclosure and bilingual layouts",async({page,context})=>{
  test.setTimeout(120000);await mkdir("test-results/refinement",{recursive:true});
  const errors:string[]=[];page.on("pageerror",e=>errors.push(e.message));
  await register(page);await page.getByLabel("Study or professional field",{exact:true}).fill("Law");
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("Profile saved. Your next search will use these preferences.",{exact:true})).toBeVisible();
  const menu=page.getByRole("button",{name:"Account menu",exact:true});
  await menu.focus();await page.keyboard.press("ArrowDown");
  await expect(page.getByRole("menuitem",{name:"My account",exact:true})).toBeFocused();
  await page.keyboard.press("ArrowDown");await expect(page.getByRole("menuitem",{name:"Sign out",exact:true})).toBeFocused();
  await page.keyboard.press("Escape");await expect(menu).toBeFocused();
  await menu.click();await page.getByRole("menuitem",{name:"My account",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Account settings",exact:true})).toBeVisible();
  const fixture=await(await context.request.post("http://127.0.0.1:55440/test/opportunity")).json();
  await page.getByRole("link",{name:"Opportunities",exact:true}).click();
  await page.getByRole("button",{name:"Find matching jobs",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(1);
  await capture(page,"test-results/refinement/results-en-375.png");
  await page.locator(".opportunity-row").getByRole("button",{name:"View details",exact:true}).click();
  const refresh=page.getByRole("button",{name:"Check summary status",exact:true});await expect(refresh).toBeVisible();
  let statusRequests=0;
  await page.route(/\/api\/opportunities\/[^/]+\/summary\?language=en$/,async route=>{statusRequests++;expect(route.request().method()).toBe("GET");await new Promise(resolve=>setTimeout(resolve,350));await route.continue();});
  await expect(refresh).toBeEnabled();await refresh.click();await expect(refresh).toBeDisabled();
  await expect(refresh).toBeEnabled();
  expect(statusRequests).toBe(1);await page.unroute(/\/api\/opportunities\/[^/]+\/summary\?language=en$/);
  await capture(page,"test-results/refinement/details-en-375.png");
  await page.getByText("Original description",{exact:true}).click();
  await expect(page.locator(".original-description")).toHaveAttribute("open","");
  await page.keyboard.press("Escape");
  await page.locator(".opportunity-row").getByRole("button",{name:"Save opportunity",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(0);
  await expect(page.getByRole("status").filter({hasText:"Opportunity saved."})).toBeVisible();
  await page.reload();await page.getByRole("button",{name:"Find matching jobs",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(0);
  await page.getByRole("link",{name:"Saved",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(1);
  await capture(page,"test-results/refinement/saved-populated-en-375.png");
  await expect(page.getByText("Opportunity saved.",{exact:true})).toHaveCount(0);
  await page.locator(".opportunity-row").getByRole("button",{name:"Not interested",exact:true}).click();
  await page.getByLabel("Reason",{exact:true}).selectOption("location");
  await page.getByLabel("Additional note — optional",{exact:true}).fill("Synthetic rejection");
  await page.getByRole("dialog").getByRole("button",{name:"Not interested",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(0);await page.reload();
  await expect(page.locator(".opportunity-row")).toHaveCount(0);
  const saved=await(await context.request.get("/service/api/opportunities?saved=true")).json();expect(saved.items).toEqual([]);
  await context.request.post(`/service/api/opportunities/${fixture.id}/feedback`,{headers:{"X-Requested-With":"CareerCards"},data:{event_id:crypto.randomUUID(),action:"restore"}});
  await page.getByRole("link",{name:"Opportunities",exact:true}).click();await page.getByRole("button",{name:"Find matching jobs",exact:true}).click();
  await page.locator(".opportunity-row").getByRole("button",{name:"Suitable",exact:true}).click();
  await expect(page.locator(".opportunity-row")).toHaveCount(0);
  expect((await(await context.request.get("/service/api/opportunities?saved=true")).json()).items).toEqual([]);
  await page.getByRole("link",{name:"My profile",exact:true}).click();
  await page.getByLabel("Your career preferences",{exact:true}).fill("Law internship after reviewing a match");
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("Profile saved. Your next search will use these preferences.",{exact:true})).toBeVisible();
  await page.getByRole("link",{name:"Notifications",exact:true}).click();
  await expect(page.getByLabel("Once per day",{exact:true})).not.toBeVisible();
  await page.getByLabel("Automatic notifications",{exact:true}).check();
  await page.getByLabel("Once per day",{exact:true}).check();
  await page.getByLabel("Delivery time",{exact:true}).fill("10:30");
  await page.getByLabel("Time zone",{exact:true}).selectOption("Europe/Berlin");
  await page.getByRole("button",{name:"Save changes",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  await capture(page,"test-results/refinement/notifications-on-en-375.png");
  await page.getByLabel("As soon as a match is found",{exact:true}).check();
  await expect(page.getByLabel("Delivery time",{exact:true})).toHaveCount(0);
  await page.getByRole("button",{name:"Save changes",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  await page.getByLabel("Automatic notifications",{exact:true}).uncheck();
  await page.getByRole("button",{name:"Save changes",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  await page.reload();await expect(page.getByLabel("Once per day",{exact:true})).not.toBeVisible();
  for(const lang of ["English","ქართული"]){
    await page.getByRole("button",{name:lang,exact:true}).click();
    for(const view of ["feed","profile","notifications","saved"]){
      await page.goto(`/?view=${view}`);await expect(page.locator(".account-trigger")).toBeVisible();
      for(const width of [375,1440]){
        await page.setViewportSize({width,height:900});
        await expect(page.locator("h1")).toBeVisible();
        expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
        await capture(page,`test-results/refinement/${view}-${lang==="English"?"en":"ka"}-${width}.png`);
      }
    }
  }
  await page.getByRole("button",{name:"ანგარიშის მენიუ",exact:true}).click();
  await page.getByRole("menuitem",{name:"გასვლა",exact:true}).click();
  await expect(page.getByRole("link",{name:"შესვლა",exact:true})).toBeVisible();
  for(const width of [375,1440]){await page.setViewportSize({width,height:900});await capture(page,`test-results/refinement/guest-ka-${width}.png`);}
  expect(errors).toEqual([]);
});
