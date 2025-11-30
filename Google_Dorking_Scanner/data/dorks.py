# data/dorks.py

DORKS_CATEGORIES = {
    "exposed_env": [
        "filetype:env",
        "intext:\"DB_PASSWORD\" ext:env",
        "inurl:/.env",
        "index of /.env",
        "filetype:env intext:\"APP_ENV\"",
        "filetype:env intext:AWS_SECRET",
        "filetype:env intext:mail_host + intext:bluehost",
        "intitle:\"index of\" .env",
        "intext:\"APP_ENV=\" | intext:\"APP_DEBUG=\" | intext:\"APP_KEY=\" ext:env"
    ],
    "admin_panels": [
        "inurl:admin",
        "inurl:login",
        "inurl:admin/login",
        "intitle:\"Admin Login\"",
        "inurl:wp-admin",
        "intitle:\"MikroTik RouterOS Managing Webpage\"",
        "inurl:\"webadmin\" filetype:nsf",
        "intitle:\"Dell Remote Access Controller\"",
        "intitle:\"ZyXEL Prestige Router\" \"Enter password\"",
        "inurl:postfixadmin intitle:\"postfix admin\" ext:php",
        "intitle:\"phpPgAdmin - Login\"",
        "inurl:\"/slxweb.dll/external?name=(custportal|webticketcust)\"",
        "intitle:\"Login - OTRS\" inurl:pl",
        "intitle:\"Zimbra Web Client Sign In\"",
        "inurl:\"/siteadmin/index.php\"",
        "inurl:\"/admin/login.php\"",
        "inurl:\"/administrator/index.php?autologin=1\""
    ],
    "sensitive_logs": [
        "filetype:log",
        "intext:\"Error\" ext:log",
        "inurl:/logs",
        "index of /logs",
        "inurl:\"/irclogs/\" ext:log",
        "\"Fatal NI connect error\" \", connecting to:\" ext:log",
        "\"SERVER_ADDR\" \"SERVER_PORT\" \"SERVER_NAME\" ext:log",
        "\"Logfile of Trend Micro HijackThis\" ext:log",
        "\"PHP Fatal error: require()\" ext:log",
        "inurl:\"/logs/www\" ext:log",
        "filetype:log inurl:\"access.log\" +intext:\"HTTP/1.1\"",
        "intext:\"Session Start * * * *:*:* *\" filetype:log",
        "ext:log \"Software: Microsoft Internet Information Services *.*\""
    ],
    "public_credentials": [
        "filetype:txt intext:\"password\"",
        "filetype:xls intext:\"password\"",
        "intext:\"api_key\"",
        "filetype:xls inurl:\"email.xls\"",
        "filetype:pst pst -from -to -date",
        "filetype:ctt Contact",
        "filetype:ctt \"msn\"",
        "inurl:\"putty.reg\"",
        "intext:\"password\" \"Login Info\" filetype:txt",
        "filetype:reg \"Terminal Server Client\"",
        "inurl:\"credentials.txt\" -github -git -gitlab",
        "intitle:\"index of\" \"users.csv\" | \"credentials.csv\" | \"accounts.csv\""
    ],
    "database_dumps": [
        "filetype:sql",
        "filetype:db",
        "index of /backup",
        "intext:\"dump\" filetype:sql",
        "filetype:sql intext:\"password\" | pass | passwd intext:username intext:INSERT INTO `users` VALUES",
        "\"-- MySQL dump\" ext:sql -git",
        "\"-- Dumping data for table\" ext:sql",
        "intitle:\"index of\" \"database.sql\"",
        "intitle:\"index of\" \"backup.sql\"",
        "filetype:sql intext:wp_users phpmyadmin",
        "intext:\"# phpMyAdmin MySQL-Dump\" filetype:txt"
    ],
    "directory_listing": [
        "intitle:\"index of\"",
        "\"Parent Directory\"",
        "intitle:\"index of\" \"parent directory\"",
        "intitle:\"index of\" \"DCIM\"",
        "intitle:\"index of\" \"ftp\" (pub | incoming)",
        "intitle:\"index of\" \"backup\"",
        "intitle:\"index of\" \"mail\"",
        "intitle:\"index of\" \"password\"",
        "intitle:\"index of\" \"secrets\"",
        "intitle:\"index of\" \"config\""
    ],
    "misconfigured_servers": [
        "inurl:phpinfo.php",
        "inurl:.git/config",
        "inurl:server-status \"apache\"",
        "inurl:server-info \"Apache Server Information\"",
        "inurl:\"/server-status\" intext:\"Apache Server Status\"",
        "intitle:\"Welcome to JBoss\"",
        "intitle:\"Test Page for Apache Installation\"",
        "inurl:\"/examples/jsp/snp/snoop.jsp\"",
        "intitle:\"index of\" \"docker-compose.yml\""
    ],
    "sensitive_files": [
        "filetype:pem",
        "filetype:key",
        "filetype:config",
        "filetype:yml intext:password",
        "filetype:ovpn",
        "filetype:kdbx",
        "filetype:rdp",
        "inurl:\"id_rsa\" -inurl:\"pub\"",
        "inurl:\"known_hosts\"",
        "filetype:json intext:\"client_secret\"",
        "filetype:xml intext:\"password\"",
        "intitle:\"index of\" \"wp-config.php\"",
        "inurl:\"wp-config.php\" intext:\"DB_PASSWORD\""
    ],
    "cloud_buckets": [
        "site:s3.amazonaws.com",
        "site:blob.core.windows.net",
        "site:googleapis.com",
        "site:drive.google.com",
        "intitle:\"index of\" \"aws_access_key_id\"",
        "intext:\"AKIA\" intext:\"AWS_SECRET_ACCESS_KEY\""
    ],
    "social_media": [
        "site:trello.com",
        "site:jira.com",
        "site:atlassian.net",
        "inurl:\"/jira/secure/Dashboard.jspa\"",
        "inurl:\"/trello/b/\""
    ],
    "project_management": [
        "inurl:\"/git/\" intitle:\"index of\"",
        "inurl:\"/gitlab/\" intitle:\"index of\"",
        "inurl:\"/jenkins/\" intitle:\"Dashboard\"",
        "intitle:\"Dashboard [Jenkins]\""
    ]
}

def get_dorks(target_domain):
    """
    Generates a list of dorks combined with the target domain.
    """
    dork_list = []
    for category, queries in DORKS_CATEGORIES.items():
        for query in queries:
            # Construct the query
            # If dork already has site: operator, don't force target domain
            if "site:" in query:
                full_query = query
            else:
                full_query = f"site:{target_domain} {query}"
                
            dork_list.append({
                "category": category,
                "dork": query,
                "full_query": full_query
            })
    return dork_list
