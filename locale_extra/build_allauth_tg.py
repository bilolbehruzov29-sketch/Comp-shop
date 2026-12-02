"""Build locale_extra/tg/LC_MESSAGES/django.po: Tajik translations for the
django-allauth strings visible to customers (allauth ships no Tajik catalog).

    python locale_extra/build_allauth_tg.py && python manage.py compilemessages -l tg
"""
import os
import pathlib

import allauth
import polib

TG = {
    "This account is currently inactive.": "Ин ҳисоб ҳоло ғайрифаъол аст.",
    "You cannot remove your primary email address.": "Шумо суроғаи асосии email-ро нест карда наметавонед.",
    "This email address is already associated with this account.": "Ин суроғаи email аллакай ба ин ҳисоб пайваст аст.",
    "The email address and/or password you specified are not correct.": "Суроғаи email ва/ё пароли воридшуда нодуруст аст.",
    "A user is already registered with this email address.": "Корбар бо ин суроғаи email аллакай қайд шудааст.",
    "Please type your current password.": "Пароли ҷории худро ворид кунед.",
    "Incorrect code.": "Рамз нодуруст аст.",
    "Incorrect password.": "Парол нодуруст аст.",
    "Invalid or expired key.": "Калид нодуруст аст ё мӯҳлаташ гузаштааст.",
    "Invalid login.": "Воридшавии нодуруст.",
    "The password reset token was invalid.": "Рамзи барқарорсозии парол нодуруст буд.",
    "Too many failed login attempts. Try again later.": "Кӯшишҳои ноком барои ворид шудан аз ҳад зиёд. Баъдтар кӯшиш кунед.",
    "The email address is not assigned to any user account.": "Ин суроғаи email ба ягон ҳисоб тааллуқ надорад.",
    "Your primary email address must be verified.": "Суроғаи асосии email бояд тасдиқ шавад.",
    "The new value must be different from the current one.": "Қимати нав бояд аз қимати ҷорӣ фарқ кунад.",
    "Be patient, you are sending too many requests.": "Лутфан сабр кунед, шумо дархостҳои аз ҳад зиёд мефиристед.",
    "Email": "Email",
    "You must type the same password each time.": "Ҳар ду маротиба паролро якхела ворид кунед.",
    "Password": "Парол",
    "Remember Me": "Маро дар хотир дор",
    "Email (again)": "Email (боз як бор)",
    "Email address confirmation": "Тасдиқи суроғаи email",
    "You must type the same email each time.": "Ҳар ду маротиба email-ро якхела ворид кунед.",
    "Password (again)": "Парол (боз як бор)",
    "Current Password": "Пароли ҷорӣ",
    "New Password": "Пароли нав",
    "New Password (again)": "Пароли нав (боз як бор)",
    "Code": "Рамз",
    "verified": "тасдиқшуда",
    "primary": "асосӣ",
    "An account already exists with this email address. Please sign in to that account first, then connect your %s account.":
        "Ҳисоб бо ин суроғаи email аллакай вуҷуд дорад. Аввал ба он ворид шавед, баъд ҳисоби %s-ро пайваст кунед.",
    "Your account has no password set up.": "Барои ҳисоби шумо парол гузошта нашудааст.",
    "Your account has no verified email address.": "Ҳисоби шумо суроғаи тасдиқшудаи email надорад.",
    "You cannot disconnect your last remaining third-party account.": "Шумо охирин ҳисоби берунаи худро ҷудо карда наметавонед.",
    "The third-party account is already connected to a different account.": "Ҳисоби берунӣ аллакай ба ҳисоби дигар пайваст аст.",
    "Account Inactive": "Ҳисоб ғайрифаъол аст",
    "This account is inactive.": "Ин ҳисоб ғайрифаъол аст.",
    "Sign In": "Даромадан",
    "Password Reset": "Барқарорсозии парол",
    "Email Addresses": "Суроғаҳои email",
    "The following email addresses are associated with your account:": "Суроғаҳои зерини email ба ҳисоби шумо пайваст мебошанд:",
    "Unverified": "Тасдиқнашуда",
    "Primary": "Асосӣ",
    "Make Primary": "Асосӣ кардан",
    "Re-send Verification": "Тасдиқро дубора фиристодан",
    "Add Email Address": "Илова кардани суроғаи email",
    "Add Email": "Илова кардани email",
    "Do you really want to remove the selected email address?": "Шумо воқеан мехоҳед суроғаи интихобшударо нест кунед?",
    "Hello from %(site_name)s!": "Салом аз %(site_name)s!",
    "Please Confirm Your Email Address": "Лутфан суроғаи email-и худро тасдиқ кунед",
    "Password Reset Email": "Мактуби барқарорсозии парол",
    "Confirm Email Address": "Тасдиқи суроғаи email",
    "Sign Out": "Баромадан",
    "Are you sure you want to sign out?": "Шумо мутмаинед, ки мехоҳед бароед?",
    "You cannot remove your primary email address (%(email)s).": "Шумо суроғаи асосии email (%(email)s)-ро нест карда наметавонед.",
    "Confirmation email sent to %(email)s.": "Мактуби тасдиқ ба %(email)s фиристода шуд.",
    "You have confirmed %(email)s.": "Шумо %(email)s-ро тасдиқ кардед.",
    "Removed email address %(email)s.": "Суроғаи email %(email)s нест карда шуд.",
    "Successfully signed in as %(name)s.": "Шумо ҳамчун %(name)s бомуваффақият ворид шудед.",
    "You have signed out.": "Шумо баромадед.",
    "Password successfully changed.": "Парол бомуваффақият иваз карда шуд.",
    "Password successfully set.": "Парол бомуваффақият гузошта шуд.",
    "Primary email address set.": "Суроғаи асосии email муқаррар шуд.",
    "Change Password": "Иваз кардани парол",
    "Forgotten your password? Enter your email address below, and we'll send you an email allowing you to reset it.":
        "Паролро фаромӯш кардед? Суроғаи email-и худро ворид кунед, мо мактуб барои барқарорсозии парол мефиристем.",
    "Reset My Password": "Барқарор кардани парол",
    "Please contact us if you have any trouble resetting your password.": "Агар ҳангоми барқарорсозии парол мушкилӣ пайдо шавад, бо мо тамос гиред.",
    "We have sent you an email. If you have not received it please check your spam folder. Otherwise contact us if you do not receive it in a few minutes.":
        "Мо ба шумо мактуб фиристодем. Агар онро нагирифта бошед, ҷузвдони спамро санҷед. Агар дар чанд дақиқа нарасад, бо мо тамос гиред.",
    "Bad Token": "Калиди нодуруст",
    "Your password is now changed.": "Пароли шумо иваз карда шуд.",
    "Set Password": "Гузоштани парол",
    "Enter your password:": "Пароли худро ворид кунед:",
    "Signup": "Бақайдгирӣ",
    "Sign Up": "Бақайдгирӣ",
    "Note": "Эзоҳ",
    "You are already logged in as %(user_display)s.": "Шумо аллакай ҳамчун %(user_display)s ворид шудаед.",
    "Warning:": "Диққат:",
    "Verify Your Email Address": "Суроғаи email-и худро тасдиқ кунед",
}

src = pathlib.Path(allauth.__file__).parent / "locale" / "ru" / "LC_MESSAGES" / "django.po"
ref = polib.pofile(str(src))
out = polib.POFile()
out.metadata = {"Content-Type": "text/plain; charset=UTF-8", "Language": "tg",
                "Plural-Forms": "nplurals=2; plural=(n != 1);", "MIME-Version": "1.0"}
for e in ref:
    if not e.obsolete and not e.msgid_plural and e.msgid in TG:
        out.append(polib.POEntry(msgid=e.msgid, msgctxt=e.msgctxt, msgstr=TG[e.msgid],
                                 flags=[f for f in e.flags if f.endswith("-format")]))
dest = pathlib.Path(__file__).resolve().parent / "tg" / "LC_MESSAGES" / "django.po"
out.save(str(dest))
print(f"{len(out)} entries written to {os.path.relpath(dest)}")
