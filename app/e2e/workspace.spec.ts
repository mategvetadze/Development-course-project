import {test,expect,Page} from "@playwright/test";

test.describe.configure({mode:"serial"});
test.beforeEach(async({context})=>{
  await context.route("**/ingest/**",route=>route.fulfill({status:200,json:{}}));
});

async function register(page:Page) {
  await page.goto("/");
  await page.locator("select[name=interface_locale]").selectOption("en");
  await page.getByRole("button",{name:"Sign in / register",exact:true}).click();
  await page.getByRole("button",{name:"Register",exact:true}).click();
  await page.getByLabel("Email",{exact:true}).fill("browser-"+Date.now()+"@example.test");
  await page.getByLabel("Password",{exact:true}).fill("synthetic-test-password");
  await page.getByRole("button",{name:"Create account",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Your profile & preferences",exact:true})).toBeVisible();
  await expect(page.locator(".session-summary")).toContainText("Signed in");
}

async function saveProfile(page:Page) {
  await page.getByLabel("Study or professional field",{exact:true}).fill("Law");
  await page.getByLabel("Skills",{exact:true}).fill("Excel, research");
  await page.getByLabel("Languages",{exact:true}).fill("English");
  await page.getByLabel("Experience, years",{exact:true}).fill("");
  await page.getByLabel("Remote",{exact:true}).check();
  await expect(page.getByLabel("Remote",{exact:true})).toBeChecked();
  await expect(page.getByLabel("Experience, years",{exact:true})).toHaveValue("0");
  await expect(page.getByLabel("Remote",{exact:true}).locator("..")).toHaveClass(/is-selected/);
  await page.getByRole("button",{name:"Save profile",exact:true}).click();
  await expect(page.getByText("Profile saved. Your next search will use these preferences.",{exact:true})).toBeVisible();
}

test("registration, saved profile, personal results, empty result and failed search remain distinct",async({page,context})=>{
  await context.request.post("http://127.0.0.1:55440/test/opportunity");
  await register(page);await saveProfile(page);
  await page.reload();
  await expect(page.getByLabel("Study or professional field",{exact:true})).toHaveValue("Law");
  await expect(page.getByLabel("Skills",{exact:true})).toHaveValue("Excel, research");
  await expect(page.getByLabel("Remote",{exact:true})).toBeChecked();
  const me=await(await context.request.get("/service/api/me")).json();
  expect(me.preferences.study_field).toBe("Law");
  await page.getByRole("link",{name:"Opportunities",exact:true}).click();
  await expect(page.getByRole("button",{name:"Find matching opportunities",exact:true})).toBeVisible();
  const result=page.waitForResponse(r=>r.url().includes("/api/opportunities?")&&r.url().includes("personalized=true"));
  await page.getByRole("button",{name:"Find matching opportunities",exact:true}).click();
  expect((await(await result).json()).personalized).toBe(true);
  await expect(page.getByRole("button",{name:"Synthetic law internship",exact:true}).first()).toBeVisible();
  await page.getByLabel("Role or organization",{exact:true}).fill("NoSuchSyntheticRole12345");
  await page.getByRole("button",{name:"Apply filters",exact:true}).click();
  await expect(page.getByRole("heading",{name:"No matches for these preferences yet",exact:true})).toBeVisible();
  await page.route("**/service/api/opportunities?**",route=>route.fulfill({status:503,json:{detail:"Service temporarily unavailable"}}));
  await page.getByRole("button",{name:"Find matching opportunities",exact:true}).click();
  await expect(page.getByRole("region",{name:"Search results"}).getByRole("alert")).toContainText("Search could not complete");
  await expect(page.getByRole("heading",{name:"No matches for these preferences yet",exact:true})).toHaveCount(0);
  await page.unroute("**/service/api/opportunities?**");
  await page.getByRole("link",{name:"My profile",exact:true}).click();
  await page.getByLabel("Study or professional field",{exact:true}).fill("Changed but not saved");
  await page.getByRole("link",{name:"Opportunities",exact:true}).click();
  await expect(page.getByRole("dialog",{name:"You have unsaved changes"})).toBeVisible();
  await page.getByRole("button",{name:"Stay on page",exact:true}).click();
  await expect(page.getByLabel("Study or professional field",{exact:true})).toHaveValue("Changed but not saved");
});

test("automatic opt-in, immediate/daily, restart, disable and real inbox delivery",async({page,context})=>{
  await register(page);await saveProfile(page);
  await page.getByRole("link",{name:"Notifications",exact:true}).click();
  await expect(page.getByLabel("Automatic notifications",{exact:true})).not.toBeChecked();
  await page.getByLabel("Automatic notifications",{exact:true}).check();
  await page.getByLabel("In the app",{exact:true}).uncheck();
  await expect(page.getByLabel("Automatic notifications",{exact:true})).toBeChecked();
  await expect(page.getByLabel("In the app",{exact:true})).toBeEnabled();
  await page.getByRole("button",{name:"Save notification preferences",exact:true}).click();
  await expect(page.locator(".notification-form").getByRole("alert")).toContainText("Choose at least one delivery channel");
  await expect(page.getByLabel("In the app",{exact:true})).toBeFocused();
  await page.getByLabel("In the app",{exact:true}).check();
  await page.getByLabel("As soon as a match is found",{exact:true}).check();
  await page.getByText("Quiet hours & more preferences",{exact:true}).click();
  await page.getByLabel("Quiet hours start",{exact:true}).fill("00:00");
  await page.getByLabel("Quiet hours end",{exact:true}).fill("00:00");
  await page.getByRole("button",{name:"Save notification preferences",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  const first=await(await context.request.post("/service/test/notifications/run",{headers:{"X-Requested-With":"CareerCards"}})).json();
  expect(first.selected).toBeGreaterThan(0);
  const second=await(await context.request.post("/service/test/notifications/run",{headers:{"X-Requested-With":"CareerCards"}})).json();
  expect(second.selected).toBe(0);
  await page.getByRole("button",{name:"Refresh",exact:true}).click();
  await expect(page.getByRole("link",{name:"Synthetic law internship",exact:true}).first()).toBeVisible();
  await page.getByLabel("Once per day",{exact:true}).check();
  await page.getByRole("button",{name:"Save notification preferences",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  await page.reload();
  await expect(page.getByLabel("Once per day",{exact:true})).toBeChecked();
  const restored=await(await context.request.get("/service/api/me")).json();
  expect(restored.notification_preferences.cadence).toBe("daily");
  await context.request.post("http://127.0.0.1:55440/test/opportunity");
  await context.request.post("/service/test/notifications/run",{headers:{"X-Requested-With":"CareerCards"}});
  const inbox=await(await context.request.get("/service/api/me/notifications")).json();
  expect(inbox.items.length).toBe(first.selected);
  await page.getByLabel("Automatic notifications",{exact:true}).uncheck();
  await page.getByRole("button",{name:"Save notification preferences",exact:true}).click();
  await expect(page.getByText("Notification preferences saved.",{exact:true})).toBeVisible();
  await page.reload();await expect(page.getByLabel("Automatic notifications",{exact:true})).not.toBeChecked();
  const disabled=await(await context.request.post("/service/test/notifications/run",{headers:{"X-Requested-With":"CareerCards"}})).json();
  expect(disabled.status).toBe("paused");
});

test("language persists on reload and desktop/mobile layouts reflow in both languages",async({page})=>{
  for(const locale of ["ka","en"]){
    await page.goto("/");await page.locator("select[name=interface_locale]").selectOption(locale);await page.reload();
    await expect(page.locator("html")).toHaveAttribute("lang",locale);
    for(const width of [375,768,1440]){
      await page.setViewportSize({width,height:900});
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);
      await expect(page.locator(".search-panel .button-primary")).toBeVisible();
    }
  }
  await page.goto("/privacy");await expect(page.getByRole("heading",{name:"Your data",exact:true})).toBeVisible();
  await page.goto("/admin");await expect(page.getByLabel("Admin token",{exact:true})).toBeVisible();
  await page.locator("select[name=interface_locale]").selectOption("ka");await page.reload();
  await expect(page.getByLabel("ადმინისტრატორის ტოკენი",{exact:true})).toBeVisible();
});
