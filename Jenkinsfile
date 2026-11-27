pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    parameters {
        choice(
            name: 'ENV',
            choices: ['qa', 'dev', 'stage'],
            description: 'Select test environment'
        )

        choice(
            name: 'BROWSER',
            choices: ['chromium', 'firefox', 'webkit'],
            description: 'Select browser'
        )

        choice(
            name: 'WORKERS',
            choices: ['2', '4', '0'],
            description: 'Select parallel workers'
        )
    }

    triggers {
        cron('H 2 * * *')
    }

    stages {

        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                bat 'python --version'

                bat 'python -m venv .venv'

                bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'

                bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
            }
        }

        stage('Install Playwright Browser') {
            steps {
                bat """
                    .venv\\Scripts\\python.exe -m playwright install ${params.BROWSER}
                """
            }
        }

        stage('Run Tests') {
            steps {
                bat 'if not exist reports mkdir reports'
                bat 'if not exist artifacts mkdir artifacts'

                bat """
                    .venv\\Scripts\\python.exe -m pytest ^
                    -v ^
                    --env=${params.ENV} ^
                    --browser=${params.BROWSER} ^
                    -n ${params.WORKERS} ^
                    --alluredir=reports/allure-results ^
                    --clean-alluredir ^
                    --junitxml=reports/junit.xml
                """
            }
        }
    }

    post {

        always {

            script {
                def allureStatus = bat(
                    returnStatus: true,
                    script: '''
                        @echo off
                        where allure >nul 2>&1
                        if errorlevel 1 exit /b 1

                        if not exist reports\\allure-results exit /b 1

                        call allure generate reports/allure-results -o reports/allure-report --clean
                    '''
                )

                if (allureStatus != 0) {
                    echo 'Allure HTML report could not be generated.'
                }
            }

            junit(
                testResults: 'reports/junit.xml',
                allowEmptyResults: true
            )

            publishHTML(target: [
                reportName: 'Playwright HTML Report',
                reportDir: 'reports',
                reportFiles: 'report.html',
                keepAll: true,
                alwaysLinkToLastBuild: true,
                allowMissing: true
            ])

            publishHTML(target: [
                reportName: 'Allure Report',
                reportDir: 'reports/allure-report',
                reportFiles: 'index.html',
                keepAll: true,
                alwaysLinkToLastBuild: true,
                allowMissing: true
            ])

            archiveArtifacts(
                artifacts: 'reports/**, artifacts/**',
                allowEmptyArchive: true
            )
        }

        success {
            echo 'Automation execution completed successfully.'
        }

        failure {
            echo 'Automation execution failed. Review the reports.'
        }
    }
}