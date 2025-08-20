/**
 * @file StudentRegistration.gs
 * @description Script para registrar alunos utilizando o StudentService.
 */

function registerStudent(formData) {
  return StudentService.registerOrUpdate(formData);
}